#include "RainDistrict.h"
#include "Components/SceneComponent.h"

#if WITH_EDITOR
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"
#include "Data/PCGPointArrayData.h"
#include "Helpers/PCGHelpers.h"
#include "UObject/StrongObjectPtr.h"
#endif

ARainDistrict::ARainDistrict()
{
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Baked city")));
    RootComponent->SetMobility(EComponentMobility::Static);
}

#if WITH_EDITOR
namespace RainGrid
{
    constexpr double ShopLine = 7.5;
    constexpr double PaveZ = .13;
    constexpr double StepX = 80.;
    constexpr double StepY = 64.;
    constexpr double Corner = 32.;
    constexpr double LaneEdge = 4.;
    const FVector Unit(1.,1.,1.);
    const FColor Sodium(255,164,94);
    const FColor Rose(255,58,104);
    const FColor Skylight(87,194,255);
    const FColor Mint(131,240,216);
    const FColor WarmWhite(255,215,169);
    const FColor CoolWhite(171,220,255);

    struct FBatch
    {
        TArray<FTransform> Transforms;
        TArray<float> Selectors;
        int32 Cull = 0;
    };

    static FString Variant(const TCHAR* Prefix, int32 N)
    {
        return FString(Prefix) + FString::FromInt(N);
    }

    struct FBuilder
    {
        ARainDistrict* Owner;
        TMap<FString, FBatch> Batches;
        int32 Points = 0;
        int32 Signs = 0;
        int32 Lights = 0;
        int32 Solids = 0;
        int32 Missing = 0;

        explicit FBuilder(ARainDistrict* InOwner) : Owner(InOwner) {}

        template<typename T>
        T* Component(const FString& Prefix)
        {
            const FName Name = MakeUniqueObjectName(Owner, T::StaticClass(), FName(*Prefix));
            T* C = NewObject<T>(Owner,Name,RF_Transactional);
            C->SetupAttachment(Owner->GetRootComponent());
            Owner->AddInstanceComponent(C);
            return C;
        }

        void Put(const FString& Asset, const FVector& Pos, double Yaw = 0., FVector Scale = Unit, float Selector = 0, int32 Cull = 0, double Tilt = 0.)
        {
            FBatch& Batch = Batches.FindOrAdd(Asset);
            Batch.Transforms.Emplace(FRotator(Tilt,Yaw,0),Pos*100.,Scale);
            Batch.Selectors.Add(Selector);
            Batch.Cull = FMath::Max(Batch.Cull,Cull);
            if (Asset==TEXT("Blade") || Asset==TEXT("Crest") || Asset==TEXT("Lintel") || Asset==TEXT("Mural"))
            {
                ++Signs;
            }
            ++Points;
        }

        void Box(const FVector& Pos, const FVector& Size, double Yaw=0.)
        {
            UBoxComponent* C = Component<UBoxComponent>(TEXT("Walk boundary"));
            C->SetMobility(EComponentMobility::Static);
            C->InitBoxExtent(Size*50.);
            C->SetRelativeLocationAndRotation(Pos*100.,FRotator(0,Yaw,0));
            C->SetCollisionProfileName(UCollisionProfile::BlockAll_ProfileName);
            C->SetCanEverAffectNavigation(false);
            C->SetHiddenInGame(true);
            C->SetVisibility(false);
            C->RegisterComponent();
            ++Solids;
        }

        void Pool(const FVector& Pos, FColor Color, float Lumens, float Distance, float Radius=.18f, float Length=.14f, float Range=53.f, float Scatter=.58f)
        {
            UPointLightComponent* C = Component<UPointLightComponent>(TEXT("Spill"));
            C->SetMobility(EComponentMobility::Movable);
            C->SetRelativeLocation(Pos*100.);
            C->SetCastShadows(false);
            C->SetIntensityUnits(ELightUnits::Lumens);
            C->SetIntensity(Lumens);
            C->SetLightColor(FLinearColor::FromSRGBColor(Color));
            C->SetAttenuationRadius(Distance*100.f);
            C->SetSourceRadius(Radius*100.f);
            C->SetSourceLength(Length*100.f);
            C->SetVolumetricScatteringIntensity(Scatter);
            C->SetMaxDrawDistance(Range*100.f);
            C->SetMaxDistanceFadeRange(Range*35.f);
            C->RegisterComponent();
            ++Lights;
        }

        void Flush()
        {
            for (auto& Entry : Batches)
            {
                const FString Path = FString::Printf(TEXT("/Game/Astra/Kit/%s.%s"),*Entry.Key,*Entry.Key);
                UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr,*Path);
                if (!Mesh)
                {
                    UE_LOG(LogTemp,Error,TEXT("Missing market part %s"),*Path);
                    ++Missing;
                    continue;
                }
                FBatch& Batch = Entry.Value;
                UInstancedStaticMeshComponent* C = Component<UInstancedStaticMeshComponent>(TEXT("Kit_")+Entry.Key);
                C->SetMobility(EComponentMobility::Static);
                C->SetStaticMesh(Mesh);
                C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                C->SetCanEverAffectNavigation(false);
                C->SetNumCustomDataFloats(1);
                C->SetCastShadow(Entry.Key!=TEXT("Skydome") && Entry.Key!=TEXT("Stripe") && Entry.Key!=TEXT("Ochre"));
                C->bAffectDistanceFieldLighting = Mesh->GetSourceModel(0).BuildSettings.DistanceFieldResolutionScale > 0.f;
                if (Batch.Cull>0) C->SetCullDistances(Batch.Cull*83,Batch.Cull*100);
                C->AddInstances(Batch.Transforms,false,false,false);
                for (int32 I=0;I<Batch.Selectors.Num();++I)
                {
                    C->SetCustomDataValue(I,0,Batch.Selectors[I],false);
                }
                C->RegisterComponent();
            }
            UE_LOG(LogTemp,Display,TEXT("Astra PCG bake: points=%d groups=%d signs=%d pools=%d bounds=%d steam=%d missing=%d"),
                   Points,Batches.Num(),Signs,Lights,Solids,Owner->SteamSockets.Num(),Missing);
        }

        void Avenue(int32 X, int32 Y)
        {
            const FVector Base(X*StepX,Y*StepY,0);
            const bool Hero = X==0 && Y==0;
            FRandomStream Rand(PCGHelpers::ComputeSeed(Owner->CitySeed+2173,X,Y));
            // The tiles abut. Paint is detached by 3 mm, with roughness at the pigment.
            for (int32 I=-5; I<5; ++I)
            {
                for (int32 J=-4; J<4; ++J)
                {
                    Put(TEXT("Asphalt"),Base+FVector(I*8.+4.,J*8.+4.,0));
                }
            }
            for (double S : {-1.,1.})
            {
                const double Yaw = S<0 ? 0. : 180.;
                const FVector Wall(X*StepX,Y*StepY+S*18.,PaveZ);
                Put(TEXT("Paving"),Wall,0,FVector(8.,3.5,.54));
                Box(Wall-FVector(0,0,.14),FVector(64,28,.28));
                for (double D : {-1.,1.}) Put(TEXT("Stripe"),Base+FVector(D*16.788,S*3.754,.003),0,FVector(30.42,.08,1));
                for (int32 I=0;I<16;++I)
                {
                    const double XX = -30.+I*4.;
                    Put(TEXT("Kerb"),Base+FVector(XX,S*LaneEdge,0),Yaw,Unit,0,95);
                    if (I%4==0) Put(TEXT("Manhole"),Base+FVector(XX-1.13,S*3.105,0),Yaw+XX,Unit,0,69);
                    if (Base.Size2D()<124. && I%3!=2)
                    {
                        const double K = S*.375*FMath::Sin(I*43.1);
                        Put(Variant(TEXT("Wash"),((I*7)+(S>0?1:3))%3),Base+FVector(XX+K,S*3.608,.002),
                            Yaw-2.,FVector(.81+.29*K,1.,1.),I*.521f,39);
                    }
                    if (I%4==2)
                    {
                        Put(TEXT("Guard"),Base+FVector(XX,S*4.351,PaveZ),Yaw,Unit,0,91);
                    }
                    else if (I%2==1)
                    {
                        Put(TEXT("Bollard"),Base+FVector(XX,S*4.386,PaveZ),Yaw,Unit,0,98);
                    }
                }
                for (int32 I=0;I<4;++I)
                {
                    const double PX = -27.+I*18.+S*.71;
                    Put(TEXT("Pole"),Base+FVector(PX,S*4.853,PaveZ),Yaw,Unit,Rand.FRandRange(0.f,31.f),203);
                    if (I<3) Put(TEXT("Wires"),Base+FVector(PX,S*4.853,PaveZ),0,Unit,0,181);
                    if ((I+(S>0?1:0))%2==0)
                    {
                        Put(TEXT("StreetLamp"),Base+FVector(PX+1.728,S*4.39,PaveZ),Yaw,Unit,0,158);
                        if (Hero) Pool(Base+FVector(PX+1.728,S*2.64,6.18),CoolWhite,554.f,11.f,.27f,.69f,115.f,1.04f);
                    }
                }
                for (int32 I=0;I<9;++I)
                {
                    const double YY = (I-4)*.824;
                    Put(TEXT("Stripe"),Base+FVector(S*30.04,YY,.005),0,FVector(3.4,.421,1.));
                }
                Put(TEXT("Signal"),Base+FVector(S*31.357,-S*4.43,PaveZ),S*90.,Unit,8.331f,151);
                Put(TEXT("Stripe"),Base+FVector(S*27.42,0,.005),0,FVector(.217,7.53,1.));
                Put(TEXT("Stripe"),Base+FVector(S*35.26,0,.004),0,FVector(.102,63.99,1.));
            }
            if (Hero)
            {
                for (int32 K=0;K<3;++K)
                {
                    Put(TEXT("Cone"),FVector(-13.614+.847*K,3.485+.096*K,.003),11.+K*8.,Unit,0,62);
                }
                Put(TEXT("Cone"),FVector(-17.946,-3.538,.003),7.,Unit,0,62);
                Put(TEXT("Marker"),FVector(-13.67,4.695,PaveZ),95.,Unit,26.99f,99);
                Put(TEXT("Marker"),FVector(6.39,-4.673,PaveZ),-98.,Unit,12.34f,98);
                Put(TEXT("Return"),FVector(16.568,-4.754,PaveZ),-18.,Unit,14.57f,61);
            }
            for (int32 I=-6;I<=6;++I)
            {
                if (I==0) continue;
                Put(TEXT("Ochre"),Base+FVector(I*4.15,0,.004),0,FVector(2.32,.124,1));
            }
            for (int32 I=-4;I<=4;++I)
            {
                Put(TEXT("Stripe"),Base+FVector(0,I*.817,.005),0,FVector(2.927,.452,1.));
            }
            for (double S : {-1.,1.}) Put(TEXT("Stripe"),Base+FVector(S*2.21,S*1.84,.005),0,FVector(.267,3.62,1.));
            for (int32 I=0;I<3;++I)
            {
                Put(TEXT("Span"),Base+FVector(-18.+I*19.6,-7.5,9.66+2.2*I),90,Unit,0,173);
            }
        }

        void Festoon(const FVector& Left, double Yaw, double Width, int32 Style)
        {
            const FTransform Frame(FRotator(0,Yaw,0),Left);
            const double U = Width/15.;
            Put(TEXT("Strand"),Left,Yaw,FVector(U,1,1),0,155);
            const double Scale = FMath::Min(U*1.689,1.08);
            for (int32 J=0;J<15;++J)
            {
                const double T = (J+.5)/15.;
                const FVector Q = Frame.TransformPosition(FVector(T*Width,0,-4.*T*(1.-T)*.86-.342-.239*Scale));
                Put(Variant(TEXT("Lantern"),J%5==2 ? 1 : Style),Q,Yaw,FVector(Scale),0,127);
            }
        }

        void EastGate()
        {
            // The junction is the warm end of the market. The rail wayleave remains clear at X=40.
            Put(TEXT("Skyway"),FVector(57.,0,10.31),90.);
            Put(TEXT("Lintel"),FVector(54.234,0,10.07),90.,FVector(2.74,1.,2.68),11.84f);
            Put(TEXT("Mural"),FVector(55.88,-.13,24.68),90.,FVector(1.23,1.47,1.23),6.56f);
            Put(TEXT("Projection"),FVector(53.99,-.128,24.92),90.,FVector(1.181,1.,1.17),6.54f,239);
            Put(TEXT("Mural"),FVector(57.946,.06,24.68),-90.,FVector(1.23,1.,1.23),2.566f);
            Put(TEXT("Mural"),FVector(48.457,13.814,18.35),90.,FVector(1.01,1,1.04),7.57f);
            Put(TEXT("Mural"),FVector(48.584,-15.291,21.484),90.,FVector(1.29,1,1.31),0.66f);
            Pool(FVector(52.931,0.,14.),Skylight,4463.f,24.1f,1.46f,4.f,175.f,3.2f);
            Pool(FVector(56.719,.608,7.61),CoolWhite,2170.f,16.1f,.46f,2.2f,155.f,1.64f);
            for (double D : {-1.,1.})
            {
                Pool(FVector(46.56,8.91*D,6.75),D<0?Skylight:Rose,1320.f,16.f,.46f,1.5f,142.f,1.97f);
                Pool(FVector(28.37,3.59*D,7.25),D<0?Sodium:Rose,821.f,14.1f,.396f,1.69f,112.f,1.83f);
                Pool(FVector(74.,4.51*D,5.56),D<0?Rose:Sodium,932.f,13.f,.46f,1.f,131.f,2.03f);
            }
            Festoon(FVector(24.38,-7.5,7.839),90.,15.,2);
            Festoon(FVector(-30.613,-7.5,8.162),90.,15.,0);
            Put(TEXT("Mural"),FVector(19.601,-7.106,27.145),0.,FVector(.78,1,.803),1.3f);
            Put(TEXT("Mural"),FVector(-9.571,6.426,30.558),180.,FVector(1.04,1,1.064),4.84f);
            Put(TEXT("Mural"),FVector(-14.586,-6.892,25.177),0.,FVector(.623,1.,.633),2.43f);
            Put(TEXT("Mural"),FVector(21.177,6.411,27.147),180.,FVector(.782,1,.779),3.64f);
            Put(TEXT("Projection"),FVector(29.194,6.184,28.22),148.,FVector(.628,1.,.661),5.1f,182);
            Put(TEXT("Lintel"),FVector(127.31,-.534,9.853),90.,FVector(3.34,1.,3.74),21.376f);
            Put(TEXT("Skyway"),FVector(130.09,0,9.923),90.);
            Pool(FVector(112.18,-.124,6.37),CoolWhite,3414.f,18.1f,1.097f,3.85f,168.f,2.9f);
            Pool(FVector(95.315,3.818,5.893),Sodium,1935.f,14.28f,1.f,2.2f,147.f,2.42f);
            Pool(FVector(-8.93,4.49,24.38),Rose,1793.f,16.1f,1.22f,3.39f,181.f,1.36f);
            Pool(FVector(18.411,-4.45,22.51),Skylight,2190.f,19.1f,1.61f,4.2f,165.f,1.55f);
        }

        void Tower(const FVector& Centre, const FVector& Half, FRandomStream& Stream, int32 Kind, bool Detailed)
        {
            const FVector Foot(2.*Half.X-1.,2.*Half.Y-1.,0.);
            const int32 Stories = Stream.RandRange(4,7);
            const double Base = PaveZ+4.25+3.6*4;
            const FVector Core = Centre+FVector(0,0,Base);
            Put(TEXT("Mass"),Centre+FVector(0,0,.12),0,FVector(Foot.X-2.16,Foot.Y-2.16,Base));
            Box(Centre+FVector(0,0,Base*.49),FVector(Foot.X+.99,Foot.Y+.99,Base*.98));
            const double Height = Stream.FRandRange(150.f,286.f);
            double Width = Foot.X*.97;
            double Depth = Foot.Y*.97;
            FVector Drift(0,0,0);
            if (Detailed)
            {
                double Z = 0.;
                for (int32 K=0;K<Stories;++K)
                {
                    const double SizeZ = (Height-Base)/Stories;
                    if (K==Stories-2 || (K==2 && Kind==3))
                    {
                        Width*=.84;
                        Depth*=.89;
                        Drift+=FVector(Stream.FRandRange(-1.23f,1.23f),Stream.FRandRange(-.57f,.57f),0);
                    }
                    Put(Variant(TEXT("Office"),Kind),Core+Drift+FVector(0,0,Z),0,FVector(Width/20.,Depth/20.,SizeZ/36.),Stream.FRandRange(2.f,220.f));
                    Z+=SizeZ;
                }
                Put(Variant(TEXT("Crown"),Stream.RandRange(0,2)),Centre+Drift+FVector(0,0,Height),0,FVector(Width/20.,Depth/20.,1.0));
                Put(TEXT("Aerial"),Centre+Drift+FVector(2.2,-1.75,Height+6.),0,FVector(1.,1.,Stream.FRandRange(.62f,1.43f)));
            }
            else
            {
                Put(TEXT("Distant"),Core,0,FVector(Width/20.,Depth/20.,(Height-Base)/180.),Stream.FRandRange(0.f,148.f));
            }
        }

        void Shop(const FTransform& Frame, double Width, int32 Seed, bool Hero, bool Close, int32 Number)
        {
            FRandomStream R(Seed);
            const double Yaw = Frame.Rotator().Yaw;
            const double W = Width/5.;
            auto P = [&](double X, double Y, double Z)
            {
                return Frame.TransformPosition(FVector(X*W,Y,Z+PaveZ));
            };
            auto Tile = [&](int32 Count)
            {
                return R.RandRange(0,Count-1)+R.FRandRange(.01f,.99f);
            };

            int32 Type = R.RandRange(0,7);
            if (Hero)
            {
                static constexpr int32 Speciality[2][12] =
                {
                    {5, 3, 4, 0, 2, 6, 7, 3, 5, 1, 4, 7},
                    {2, 0, 7, 4, 5, 3, 2, 0, 6, 7, 4, 1}
                };
                const int32 N = FMath::Clamp(FMath::RoundToInt((Frame.GetLocation().X+29.475)/5.361),0,11);
                Type = Speciality[Frame.GetLocation().Y>0?1:0][N];
            }
            const double Cx = Frame.GetLocation().X;
            const double Cy = Frame.GetLocation().Y;
            const bool Alley = !Hero && FMath::Abs(Cx)<2.1 && FMath::Abs(Cy)<31.;
            if (Alley)
            {
                static constexpr int32 Lanes[2][5] = { {1,0,6,5,7}, {5,4,7,2,3} };
                const int32 Gate = FMath::Clamp(FMath::FloorToInt((FMath::Abs(Cy)-7.5)/4.55),0,4);
                Type = Lanes[Cx>0?0:1][Gate];
            }
            const int32 Storey = R.RandRange(0,2);
            const int32 Hood = R.RandRange(0,5);
            const bool Kitchen = Type==0 || Type==5 || Type==7;
            const bool Canopy = Kitchen || (Type!=4 && R.FRand()<.64f);
            const double Setback = Canopy ? .13 : .046;
            Put(Variant(TEXT("Shop"),Type),P(0,0,0),Yaw,FVector(W,1,1),FRandomStream(Seed+124).FRandRange(.052f,15.924f));
            if (Kitchen)
            {
                Owner->SteamSockets.Add(P(-1.76,.02,1.543)*100.);
                Box(P(-.42,.478,.481),FVector(3.47*W,.982,.958),Yaw);
            }
            if (Canopy)
            {
                Put(Variant(TEXT("Awning"),Hood),P(0,0,3.024),Yaw,FVector(W,1,1),0,123);
                if (Close) Owner->DripSockets.Add(P(.37,1.17,2.49)*100.);
            }
            const float Heading = Tile(32);
            Put(TEXT("Lintel"),P(0,Setback+.172,3.566),Yaw,FVector(W*.98,1.,.961),Heading);
            for (int32 Floor=0;Floor<4;++Floor)
            {
                const double Z = 4.25 + Floor*3.6;
                Put(Variant(TEXT("Floor"),Storey),P(0,0,Z),Yaw,FVector(W,1,1),Tile(64));
                if (Floor>0 && R.FRand()<.51f)
                {
                    Put(TEXT("Lintel"),P(0,Storey==1?.41:1.234,Z+.918),Yaw,FVector(W*R.FRandRange(.62f,.972f),1,.80),Tile(32),191);
                }
                else if (R.FRand()<.47f)
                {
                    Put(TEXT("Condenser"),P(-1.18,Storey==1?.58:1.371,Z+.69),Yaw,Unit,0,81);
                }
            }
            if (Close)
            {
                Put(TEXT("PipeBank"),P(.0,.29,4.255),Yaw,FVector(W,1,1),0,95);
                if (Number%2==0) Put(TEXT("Riser"),P(-2.02,.471,4.27),Yaw,Unit,0,118);
                if (R.FRand()<.23f) Put(TEXT("Scaffold"),P(0,.624,4.12),Yaw,FVector(W,1,1),0,115);
            }
            // Some signs are broadside wall panels, some are readable in both directions along the street.
            const bool Blade = Hero || R.FRand()<.76f;
            const double X = R.FRandRange(1.51f,2.17f);
            if (Blade)
            {
                const int32 Stack = R.RandRange(1,3);
                const double Offset = Storey==1 ? .88 : 1.54;
                const double First = R.FRandRange(5.775f,7.142f);
                for (int32 J=0;J<Stack;++J)
                {
                    const double H = First+4.934*J;
                    Put(TEXT("Arm"),P(X,Offset-.221,H),Yaw,Unit,0,131);
                    Put(TEXT("Blade"),P(X,Offset+.604,H),Yaw-90.+R.FRandRange(-2.f,2.f),
                        FVector(R.FRandRange(.855f,1.17f),1.,R.FRandRange(.88f,1.02f)),Tile(64),219,R.FRandRange(-.54f,.54f));
                }
            }
            if (R.FRand()<.78f)
            {
                Put(TEXT("Crest"),P(-1.99,.998,R.FRandRange(3.064f,4.964f)),Yaw-90.,FVector(.83,.81,.85),Tile(32),154);
            }
            if (R.FRand()<.71f)
            {
                const double Stretch=R.FRandRange(.69f,1.27f);
                Put(TEXT("Blade"),P(-1.393,Storey==1?.493:1.264,R.FRandRange(10.f,14.47f)),Yaw,FVector(W*1.33,1.,Stretch),Tile(64),243);
            }
            if (Close)
            {
                if (Kitchen)
                {
                    for (int32 J=0;J<4;++J)
                    {
                        const int32 Tint = (Hood+Number)%3;
                        Put(Variant(TEXT("Lantern"),Tint),P(-1.82+J*.822,1.102,2.105+.075*FMath::Sin(J*2.)),Yaw,Unit,0,80);
                    }
                    Put(TEXT("Board"),P(1.918,.831,.01),Yaw-13.,Unit,Heading,61);
                }
                else if (Type==4 || Type==2)
                {
                    const int32 N = Type==4 ? 2 : 1;
                    for (int32 J=0;J<N;++J)
                    {
                        const double V = Type==4 ? -1.571+J*1.037 : 1.3;
                        Put(Variant(TEXT("Vend"),(Number+J)%3),P(V,.507,.01),Yaw,Unit,Tile(32),101);
                        Box(P(V,.493,.897),FVector(.981,.944,1.79),Yaw);
                    }
                    Put(TEXT("Crates"),P(-.115,.693,.008),Yaw+7.,Unit,0,61);
                    Owner->SteamSockets.Add(P(.59,1.652,.068)*100.);
                }
                else
                {
                    if (Number%3==1) Put(TEXT("Bicycle"),P(-.98,2.573,0),Yaw+11.,Unit,0,73,-1.);
                    Put(TEXT("Board"),P(1.575,.813,.0),Yaw+R.FRandRange(-19.f,17.f),Unit,Tile(32),64);
                    if (R.FRand()<.4f) Put(TEXT("Crates"),P(-1.566,.482,.01),Yaw,Unit,0,64);
                }
            }
            if (Close && !Alley)
            {
                if (Kitchen || Type==3)
                {
                    Put(Variant(TEXT("Fern"),(Number+Type)%3),P(-2.051,.484,.002),Yaw+Number*34.,
                        FVector(.866,.877,.88+Number*.072),0,54);
                    if (Number%2==1)
                        Put(Variant(TEXT("Fern"),(Number+Type+1)%3),P(-1.864,.776,.003),Yaw-87.,
                            FVector(.672,.712,.68),0,51);
                }
                if ((Kitchen && Number%2==0) || (Type==4 && Number%2!=0))
                {
                    Put(Variant(TEXT("Banner"),(Number+Hood)%3),P(-2.061,.794,2.875),Yaw,FVector(1.,1.,.976),
                        Heading+Type,86);
                }
                if (Type==4) Put(TEXT("Return"),P(.748,.362,.006),Yaw-7.,FVector(.842,.849,.918),Heading,58);
            }
            if (Alley)
            {
                if (Cx>0 && Number%2==0)
                    Pool(P(.426,1.078,2.576),Kitchen?Sodium:CoolWhite,121.f,4.43f,.271f,.786f,48.f,.631f);
                if (Cx<0 && Number%2==1)
                    Pool(P(.39,1.026,2.355),Kitchen?Sodium:Rose,110.f,4.97f,.163f,.554f,46.f,.921f);
            }
            if (Close && (Kitchen || Type==1 || Type==4))
            {
                Put(TEXT("AdRack"),P(2.164,.208,1.328),Yaw,FVector(.687,.748,.712),Heading,57);
            }
            if ((Hero && Number%3==1) || (!Hero && R.FRand()<.137f))
            {
                const int32 Design = Kitchen ? 0 : (Type%2)+1;
                const double Size = Hero?.799:.727;
                Put(Variant(TEXT("Marquee"),Design),P(-1.22,2.012,Kitchen?5.09:6.683),Yaw+90.,
                    FVector(Size),Tile(8),148);
            }
            if (Hero)
            {
                const FColor Tone = Kitchen ? Sodium : (Type==4 ? Skylight : (Type==2 ? WarmWhite : CoolWhite));
                Pool(P(-.29,.842,2.351),Tone,Kitchen ? 197.f:141.f,5.9f,.212f,1.743f,78.f,.74f);
                if (Number%2==0)
                {
                    const FColor Side = R.FRand()<.41f ? Rose : (R.FRand()<.63f ? Skylight : Mint);
                    Pool(P(X,2.579,5.148),Side,679.f,11.3f,.44f,.81f,91.f,1.62f);
                }
            }
        }

        void Lot(const FTransform& Frame, const FVector& Half, int32 Seed, float Density)
        {
            const FVector C = Frame.GetLocation();
            FRandomStream R(Seed);
            Tower(C,Half,R,R.RandRange(0,3),Density>.38f);
            for (int32 Face=0;Face<4;++Face)
            {
                const FQuat Heading(FRotator(0,Face*90.,0));
                const bool AlongX = Face%2==0;
                const double Offset = AlongX ? Half.Y : Half.X;
                const double Length = 2.*(AlongX ? Half.X : Half.Y);
                const FVector Origin = C+Heading.RotateVector(FVector(0,Offset,0));
                const bool Hero = FMath::Abs(Origin.Y)<7.55 && AlongX && FMath::Abs(Origin.X)<32.;
                const bool Close = Origin.Size2D()<93.;
                const bool InAlley = (FMath::Abs(FMath::Abs(FMath::Fmod(Origin.X+4000.,StepX))-StepX)<2.1 || FMath::Abs(FMath::Fmod(Origin.X+4000.,StepX))<2.1) && !AlongX;
                if (!Owner->DistrictRings && !Hero && !InAlley)
                {
                    const double Span = Length*.73;
                    Put(TEXT("RoomsPanel"),Origin+FVector(0,0,9.52),Face*90.,FVector(Length/10.,1.,1.85),R.FRandRange(0.f,64.f));
                    Put(TEXT("Lintel"),Origin+Heading.RotateVector(FVector(0,.34,7.03)),Face*90.,FVector(Span/4.78,1.,3.8),R.FRandRange(0.f,31.f));
                    continue;
                }
                const int32 Count = FMath::Max(1,FMath::RoundToInt(Length/5.));
                const double Width = Length/Count;
                for (int32 B=0;B<Count;++B)
                {
                    const FVector Centre = Origin+Heading.RotateVector(FVector(-Length*.5+(B+.5)*Width,0,0));
                    Shop(FTransform(Heading,Centre),Width,PCGHelpers::ComputeSeed(Seed,Face,B),Hero,Close,B);
                }
            }
        }

        void Build()
        {
            const int32 Rings = Owner->DistrictRings;
            Put(TEXT("Skydome"),FVector::ZeroVector);
            Box(FVector(0,0,-.411),FVector((2*Rings+3)*StepX,(2*Rings+3)*StepY,.822));
            for (int32 I=-Rings-1;I<=Rings+1;++I)
            {
                for (int32 J=-Rings-1;J<=Rings+1;++J)
                {
                    if (FMath::Abs(I)<=Rings && FMath::Abs(J)<=Rings)
                    {
                        Avenue(I,J);
                    }
                    else
                    {
                        for (int A=-5;A<5;++A) for (int B=-4;B<4;++B)
                        {
                            Put(TEXT("Asphalt"),FVector(I*StepX+A*8.+4,J*StepY+B*8.+4,0.));
                        }
                    }
                }
            }

            // PCG points represent plots. Persistent seeds are spatial, independent of iteration order.
            TStrongObjectPtr<UPCGPointArrayData> Plots(NewObject<UPCGPointArrayData>());
            Plots->SetNumPoints((2*Rings+1)*(2*Rings+2)*4);
            auto Transforms = Plots->GetTransformValueRange();
            auto Max = Plots->GetBoundsMaxValueRange();
            auto Min = Plots->GetBoundsMinValueRange();
            auto Seeds = Plots->GetSeedValueRange();
            auto Densities = Plots->GetDensityValueRange();
            int32 N = 0;
            for (int32 I=-Rings;I<=Rings;++I)
            {
                for (int32 J=-Rings-1;J<=Rings;++J)
                {
                    for (int32 A : {-1,1}) for (int32 B : {-1,1})
                    {
                        const FVector C(I*StepX+16.875*A,(J+.5)*StepY+13.125*B,0);
                        const FVector Half(15.125,11.375,9.39);
                        Transforms[N] = FTransform(C);
                        Max[N] = Half;
                        Min[N] = -Half;
                        Seeds[N] = PCGHelpers::ComputeSeed(Owner->CitySeed,I*5+A,J*5+B);
                        Densities[N] = FMath::Clamp(1.f-static_cast<float>(C.Size2D())/278.f,.1f,1.f);
                        ++N;
                    }
                }
            }
            for (int32 Plot=0;Plot<Plots->GetNumPoints();++Plot)
            {
                Lot(Transforms[Plot],Max[Plot],Seeds[Plot],Densities[Plot]);
            }

            EastGate();
            if (!Rings)
            {
                // The short view into the next two podiums already needs a lit ground floor.
                for (int32 Side : {-1,1}) for (int32 J : {-1,1})
                {
                    const FVector C(80.+16.875*Side,18.875*J,0);
                    const int32 Seed = PCGHelpers::ComputeSeed(Owner->CitySeed,5+Side,J<0?-4:-1);
                    Lot(FTransform(C),FVector(15.125,11.375,9.39),Seed,.79f);
                    FRandomStream R(Seed+31);
                    for (int32 K=0;K<5;++K)
                    {
                        const FVector Centre = C+FVector(-12.+K*6.,-J*11.375,0);
                        Shop(FTransform(FRotator(0,J<0?0.:180.,0),Centre),6.,R.GetUnsignedInt(),false,false,K);
                    }
                }
            }
            // The skyline holds beyond the playable streets.
            for (int I=-Rings-4;I<=Rings+4;++I)
            {
                for (int J=-Rings-4;J<=Rings+3;++J)
                {
                    if (FMath::Abs(I)<=Rings && J>=-Rings-1 && J<=Rings) continue;
                    if (!Rings && I==1 && (J==-1 || J==0)) continue;
                    FRandomStream R(PCGHelpers::ComputeSeed(Owner->CitySeed,I,J));
                    for (int Part : {-1,1})
                    {
                        const FVector Centre(StepX*I+17.*Part,(J+.5)*StepY+R.FRandRange(-4.f,4.f),0.);
                        const double High = R.FRandRange(151.f,292.f);
                        Put(TEXT("Distant"),Centre,0,FVector(R.FRandRange(1.062f,1.593f),R.FRandRange(1.44f,2.19f),High/180.),R.FRandRange(1.f,135.f));
                    }
                }
            }
            Flush();
        }
    };
}
#endif

int32 ARainDistrict::Bake(int32 Seed, int32 Rings)
{
#if WITH_EDITOR
    if (!GetInstanceComponents().IsEmpty() || Rings<0 || Rings>6) return -1;
    CitySeed = Seed;
    DistrictRings = Rings;
    RainGrid::FBuilder Builder(this);
    Builder.Build();
    MarkPackageDirty();
    return Builder.Missing ? -1 : Builder.Points;
#else
    return -1;
#endif
}
