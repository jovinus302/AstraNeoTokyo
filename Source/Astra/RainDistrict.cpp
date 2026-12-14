#include "RainDistrict.h"
#include "Components/SceneComponent.h"

#if WITH_EDITOR
#include "Components/BoxComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Engine/CollisionProfile.h"
#include "Engine/StaticMesh.h"
#include "MarketPoints.h"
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

    struct FBay
    {
        FTransform Frame;
        double Width;
        int32 Seed;
        int32 Number;
        bool Hero;
        bool Close;
    };

    struct FBuilder
    {
        ARainDistrict* Owner;
        FMarketPoints Layout;
        TArray<FBay> Bays;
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
            if (Asset.StartsWith(TEXT("Blade")) || Asset.StartsWith(TEXT("Crest")) || Asset==TEXT("Lintel") || Asset==TEXT("Mural"))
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

        void Pool(const FVector& Pos, FColor Color, float Lumens, float Distance, float Radius=.18f, float Length=.14f, float Range=53.f, float Scatter=.58f, bool Canopy=false, double Yaw=0.)
        {
            UPointLightComponent* C;
            if (Canopy)
            {
                USpotLightComponent* Down = Component<USpotLightComponent>(TEXT("Canopy"));
                // Aim toward the counter, keeping the outer lobe off the canvas above it.
                Down->SetRelativeRotation(FRotator(-71.,Yaw-90.,0.));
                Down->SetInnerConeAngle(68.f);
                Down->SetOuterConeAngle(85.f);
                Lumens *= .564f;
                Radius = .286f;
                Length = .64f;
                C = Down;
            }
            else C = Component<UPointLightComponent>(TEXT("Spill"));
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
            Batches.KeySort([](const FString& A, const FString& B) { return A<B; });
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
                Layout.Scatter(Owner->CitySeed,Entry.Key,Mesh->GetBoundingBox(),Batch.Transforms,Batch.Selectors);
                UInstancedStaticMeshComponent* C = Component<UInstancedStaticMeshComponent>(TEXT("Kit_")+Entry.Key);
                C->SetMobility(EComponentMobility::Static);
                C->SetStaticMesh(Mesh);
                C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                C->SetCanEverAffectNavigation(false);
                C->SetNumCustomDataFloats(1);
                C->SetCastShadow(Entry.Key!=TEXT("Skydome") && Entry.Key!=TEXT("Stripe") &&
                    Entry.Key!=TEXT("Ochre") && Entry.Key!=TEXT("FogBank") && Entry.Key!=TEXT("Aurelia") &&
                    !Entry.Key.StartsWith(TEXT("Distant")));
                C->bAffectDistanceFieldLighting = Mesh->GetSourceModel(0).BuildSettings.DistanceFieldResolutionScale > 0.f;
                if (Batch.Cull>0) C->SetCullDistances(Batch.Cull*83,Batch.Cull*100);
                C->AddInstances(Batch.Transforms,false,false,false);
                for (int32 I=0;I<Batch.Selectors.Num();++I)
                {
                    C->SetCustomDataValue(I,0,Batch.Selectors[I],false);
                }
                C->RegisterComponent();
            }
            if (!Layout.Publish()) ++Missing;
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
                    Put((I==0 || I==15)?TEXT("KerbEnd"):TEXT("Kerb"),Base+FVector(XX,S*LaneEdge,0),Yaw,Unit,0,95);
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
                        Box(Base+FVector(XX,S*4.351,PaveZ+.397),FVector(2.542,.113,.783));
                    }
                    else if (I%2==1)
                    {
                        Put(TEXT("Bollard"),Base+FVector(XX,S*4.386,PaveZ),Yaw,Unit,0,98);
                        Box(Base+FVector(XX,S*4.386,PaveZ+.354),FVector(.176,.176,.709));
                    }
                }
                for (int32 I=0;I<4;++I)
                {
                    const double PX = -27.+I*18.+S*.71;
                    Put(TEXT("Pole"),Base+FVector(PX,S*4.853,PaveZ),Yaw,Unit,Rand.FRandRange(0.f,31.f),203);
                    Box(Base+FVector(PX,S*4.853,PaveZ+3.442),FVector(.291,.291,6.884));
                    if (I<3) Put(TEXT("Wires"),Base+FVector(PX,S*4.853,PaveZ),0,Unit,0,181);
                    if ((I+(S>0?1:0))%2==0)
                    {
                        Put(TEXT("StreetLamp"),Base+FVector(PX+1.728,S*4.39,PaveZ),Yaw,Unit,0,158);
                        Box(Base+FVector(PX+1.728,S*4.39,PaveZ+2.841),FVector(.174,.174,5.682));
                        Pool(Base+FVector(PX+1.728,S*2.64,6.18),CoolWhite,Hero?554.f:611.f,11.f,.27f,.69f,Hero?115.f:74.f,1.04f);
                    }
                }
                for (int32 I=0;I<9;++I)
                {
                    const double YY = (I-4)*.824;
                    Put(TEXT("Stripe"),Base+FVector(S*30.04,YY,.005),0,FVector(3.4,.421,1.));
                }
                Put(TEXT("Signal"),Base+FVector(S*31.357,-S*4.43,PaveZ),S*90.,Unit,8.331f,151);
                Put(TEXT("Stripe"),Base+FVector(S*27.42,0,.005),0,FVector(.217,7.53,1.));
                for (double T : {-1.,1.})
                {
                    Put(TEXT("Stripe"),Base+FVector(S*35.26,T*18.313,.004),0,FVector(.102,27.31,1.));
                    for (int I=0;I<5;++I)
                    {
                        Put(TEXT("Stripe"),Base+FVector(S*(35.79+.782*I),T*5.169,.006),0,FVector(.373,2.34,1.));
                    }
                }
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
                const float Sleeve = float((J*5+Style*7)%16)+(.04f+.059f*J);
                Put(Variant(TEXT("Lantern"),J%5==2 ? 1 : Style),Q,Yaw+8.*FMath::Sin(J*2.),FVector(Scale),Sleeve,127);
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

        void SkyGallery()
        {
            // Continue the aquarium display above the station quarter. The top
            // and bottom of the group sit between express lanes at 74.7/119.3 m.
            Put(TEXT("SkyLens"),FVector(15.381,-6.953,88.39),0,Unit,10.346f);
            Put(TEXT("SkyLens"),FVector(15.381,6.953,88.39),180.,Unit,18.761f);
            for (double D : {-1.,1.})
            {
                Pool(FVector(15.381,5.624*D,88.53),Skylight,3193.f,13.f,1.223f,6.43f,106.f,2.49f);
            }
            auto Image = [&](double X,double Y,double Z,float Scale,int32 Index)
            {
                Put(TEXT("Aurelia"),FVector(X,Y,Z),0,FVector(Scale),float(Index)+Scale,195);
            };
            Image(15.331,-.96,94.56,.981f,1);
            Image(7.32,2.92,100.341,.521f,2);
            Image(24.06,2.18,89.279,.632f,6);
            Image(10.42,3.61,85.148,.318f,3);
            Image(27.86,-3.76,90.691,.292f,5);
            Pool(FVector(15.31,-.289,95.91),Skylight,7846.f,21.f,3.83f,3.94f,129.f,2.08f);
            Pool(FVector(7.199,1.318,100.58),Rose,3650.f,14.1f,1.642f,2.47f,113.f,1.772f);
        }

        void Tower(const FVector& Centre, const FVector& Half, FRandomStream& Stream, int32 Kind, bool Detailed)
        {
            constexpr double Base = PaveZ+4.25+3.6*4;
            const FVector Core = Centre+FVector(0,0,Base);
            const bool Hero = FMath::Abs(Centre.Y)<20. && FMath::Abs(Centre.X)<20.;
            const bool Station = FMath::IsNearlyEqual(Centre.X,63.125,.01) && FMath::Abs(Centre.Y)<20.;
            if (Hero)
                Kind = Centre.X<0. ? (Centre.Y<0. ? 6 : 0) : (Centre.Y<0. ? 5 : 7);
            if (Station)
                Kind = Centre.Y<0 ? 4 : 1;
            const FVector Foot(2.*Half.X-1.,2.*Half.Y-1.,0.);
            Put(TEXT("Mass"),Centre+FVector(0,0,.12),0,FVector(Foot.X-2.16,Foot.Y-2.16,Base-.17));
            Put(TEXT("Mass"),Centre+FVector(0,0,Base-.33),0,FVector(Foot.X+.97,Foot.Y+.96,.35));
            Box(Centre+FVector(0,0,Base*.49),FVector(Foot.X+.99,Foot.Y+.99,Base*.98));
            const double Height = (Station && Kind==4) ? 279.16 :
                (Hero && Centre.X<0 && Centre.Y<0 ? 159.24 : Stream.FRandRange(152.f,285.f));
            const int32 Stories = FMath::RoundToInt((Height-Base)/36.);
            double Width = Foot.X * (Hero || Station ? .959 : Stream.FRandRange(.743f,.986f));
            double Depth = Foot.Y * (Hero || Station ? .974 : Stream.FRandRange(.798f,.982f));
            if (Kind==4) Width = FMath::Min(Width,Depth*1.145);
            const bool Round = Kind==4;
            const FVector Lower(Width/20.,Depth/20.,1.);
            FVector Drift(0,0,0);
            if (Detailed)
            {
                const bool Terrace = Stream.FRand()<.753f || Station;
                const double SizeZ = (Height-Base)/Stories;
                for (int32 K=0;K<Stories;++K)
                {
                    const double Z = K*SizeZ;
                    if ((Terrace && K==Stories-2) || (K==2 && Kind==3 && Stories>4))
                    {
                        if (Kind==5)
                            Put(TEXT("Mass"),Core+Drift+FVector(0,0,Z-.216),0,FVector(Width*.93,Depth*.93,.274));
                        Width*=Stream.FRandRange(.641f,.876f);
                        Depth*=Stream.FRandRange(.724f,.92f);
                        Drift+=FVector(Stream.FRandRange(-1.23f,1.23f),Stream.FRandRange(-.57f,.57f),0);
                    }
                    Put(Variant(TEXT("Office"),Kind),Core+Drift+FVector(0,0,Z),0,FVector(Width/20.,Depth/20.,SizeZ/36.),Stream.FRandRange(2.f,220.f));
                    if ((K==1 && (Station || Stream.FRand()<.233f)) || (K==Stories-1 && (Hero || Stream.FRand()<.173f)))
                    {
                        const FVector Size(Width/20.,Depth/20.,K==1?1.31:.93);
                        Put(Round?TEXT("Ribbon0"):TEXT("Ribbon1"),Core+Drift+FVector(0,0,Z+4.95),0,Size,Stream.FRandRange(1.f,32.f));
                    }
                }
                const FVector Top = Centre+Drift+FVector(0,0,Height);
                const FVector Size(Width/20.,Depth/20.,1.);
                const double Tint = Stream.FRandRange(.01f,.991f);
                const int32 Crown = Round ? 3 : (Kind==5 ? 4 : (Kind==6 || Tint<.41 ? 5 : Stream.RandRange(0,2)));
                // The last camera looks across the service street at the round
                // interchange. Leave the neighbouring projection sockets intact.
                const bool Interchange = FMath::IsNearlyEqual(Centre.X,16.875,.01) &&
                    FMath::IsNearlyEqual(Centre.Y,45.125,.01);
                const bool Lounge = Round && !Station && (Interchange || (Height<265. && Tint>.712));
                const bool Depot = Crown<3 && (Station || (Crown==1 && Tint<.696));
                if (Depot)
                    Put(TEXT("Exchange"),Top,0,Size,Tint);
                else
                    Put(Variant(TEXT("Crown"),Crown),Top,0,Size,Tint);
                if (Lounge)
                {
                    // The occupied floors end below 300 m. Only the steel
                    // crown and aviation lamps may clear that height.
                    const double Stretch = FMath::Clamp((299.8-Height-8.039)/12.,.55,1.);
                    Put(TEXT("LanternDeck"),Top+FVector(0,0,8.039),0,FVector(Size.X,Size.Y,Stretch),Tint+37.f);
                    if (Interchange)
                    {
                        Pool(Top+FVector(-2.137,-3.811,10.801),Sodium,1249.f,12.31f,1.76f,1.47f,170.f,2.37f);
                        Pool(Top+FVector(3.73,2.81,20.87),Skylight,4336.f,20.5f,2.47f,2.84f,183.f,3.8f);
                    }
                }
                if (Crown==5)
                {
                    Put(Variant(TEXT("Plant"),Stream.RandRange(0,1)),Top+Size*FVector(4.614,-4.396,1.31),0,Size);
                    Put(TEXT("Plant0"),Top+Size*FVector(3.824,1.31,1.31),0,Size);
                    if (Tint<.626)
                        Put(TEXT("Uplink0"),Top+Size*FVector(-.124,8.936,1.686),0,Size,Stream.FRandRange(.1f,31.84f));
                }
                const bool Tall = Crown==4 || (Crown==3 && Station) || (Crown<3 && Tint>.71);
                if (Tall || Crown!=3)
                {
                    // Keep exactly the same one random draw for either cap.
                    const float Stretch = Tall ? Stream.FRandRange(.44f,1.135f) : Stream.FRandRange(.41f,1.17f);
                    if (Depot)
                        Put(TEXT("Mast0"),Top+Size*FVector(1.714,0,12.98),0,FVector(Size.X,Size.Y,.56+.337*Stretch),Tint);
                    else if (Tall)
                    {
                        const bool Pair = Crown==4 && (Centre.X<30. || Tint<.21);
                        Put(Pair?TEXT("Mast0"):TEXT("Spire"),Top+FVector(0,0,Crown==4?14.41:6.288),
                            0,FVector(Size.X,Size.Y,Stretch),Tint);
                    }
                    else
                        Put(TEXT("Aerial"),Top+Size*FVector(-3.29,-2.833,5.97),0,FVector(1.,1.,Stretch));
                }
            }
            else
            {
                Put(Variant(TEXT("Distant"),Kind%4),Core,0,FVector(Width/20.,Depth/20.,(Height-Base)/180.),Stream.FRandRange(0.f,148.f));
            }

            // Show long displays towards a full street. Keep the narrow service cuts clear.
            const double FacingY = FMath::GridSnap(Centre.Y,StepY) > Centre.Y ? 1. : -1.;
            const double FacingX = FMath::GridSnap(Centre.X,StepX) > Centre.X ? -1. : 1.;
            if (!Hero && !Station && Stream.FRand()<.439f)
            {
                const double Scale = Stream.FRandRange(.846f,1.42f);
                const double Offset = Stream.FRandRange(-2.571f,2.572f);
                const FVector C(Offset,FacingY*(Lower.Y*10.1+.317),Scale*10.64);
                const float Design = Stream.FRandRange(.001f,7.998f);
                Put(TEXT("Mural"),Core+C,FacingY<0?180.:0.,FVector(Scale,1.,Scale),Design);
                if (Stream.FRand()<.159f)
                {
                    Put(TEXT("Projection"),Core+C+FVector(0,FacingY*1.283,1.071),FacingY<0?180.:0.,
                        FVector(Scale*.92,1,Scale*.932),Design,241);
                }
            }
            if (!Station && Stream.FRand()<(Hero?.822f:.531f))
            {
                const double Size = Stream.FRandRange(3.913f,6.41f);
                const FVector Location(FacingX*(Lower.X*10.29+.43),Stream.FRandRange(-3.52f,3.52f),4.88+Size*2.37);
                Put(TEXT("Blade"),Core+Location,FacingX<0?90.:-90.,FVector(Size,2.57,Size),Stream.FRandRange(.01f,63.99f));
            }
        }

        void Line(int32 Rings)
        {
            FRandomStream Station(PCGHelpers::ComputeSeed(Owner->CitySeed,72,85));
            constexpr double Top = 8.43;
            for (int32 Span=-57;Span<=57;++Span)
            {
                const double Y = Span*16.;
                Put(TEXT("RailDeck"),FVector(40,Y,Top),90.,Unit,Station.FRandRange(.1f,31.99f));
                Put(TEXT("RailPier"),FVector(40,Y+8.,0),90.,Unit,Station.FRandRange(.1f,31.99f));
                if (FMath::Abs(Y)<(Rings+1)*StepY)
                {
                    Box(FVector(40,Y+8.,3.42),FVector(2.452,1.86,6.84));
                    if (Span%2==0 || FMath::Abs(Span)<4)
                        Pool(FVector(40,Y,6.686),CoolWhite,741.f,9.97f,.267f,2.52f,104.f,.739f);
                }
                if (Span==2 || Span==3 || Span==-6 || Span==-7)
                {
                    Put(TEXT("RailStop"),FVector(37.212,Y,Top),90.,Unit,Station.FRandRange(1.f,32.f));
                    Pool(FVector(37.49,Y,12.09),CoolWhite,950.f,8.49f,.27f,2.74f,84.f,1.39f);
                    for (double D : {-1.,1.})
                        Box(FVector(35.965,Y+3.612*D,4.18),FVector(.869,.666,8.361));
                }
            }
        }

        void Perimeter(int32 Rings)
        {
            // Cover the last row of podiums and finish the walkable streets at a line of works.
            const double EdgeX = (Rings+.5)*StepX+4.;
            const double EdgeY = (Rings+1)*StepY-4.;
            FRandomStream Rand(PCGHelpers::ComputeSeed(Owner->CitySeed,769,273));
            for (double Side : {-1.,1.})
            {
                for (int32 I=-Rings;I<=Rings;++I)
                {
                    const FVector Extent(I*StepX,Side*(EdgeY-14.),PaveZ);
                    Put(TEXT("Paving"),Extent,0,FVector(8.,3.5,.54));
                    Box(Extent-FVector(0,0,.14),FVector(64,28,.28));
                    Put(TEXT("TrafficArch"),FVector(Side*(EdgeX-3.887),I*StepY,0),Side*90.,Unit,Rand.FRandRange(.1f,31.98f));
                    Pool(FVector(Side*(EdgeX-5.957),I*StepY,4.318),Sodium,1069.f,14.f,.43f,2.3f,131.f,1.27f);
                    for (double Lane : {-1.,1.})
                    {
                        const double X = I*StepX+Lane*40.;
                        if (Lane>0 && I<Rings && X!=40.)
                            Put(TEXT("TrafficArch"),FVector(X,Side*(EdgeY-2.654),0),Side>0?180.:0.,Unit,Rand.FRandRange(.21f,31.88f));
                    }
                }
                for (double X=-EdgeX+2.;X<EdgeX;X+=4.)
                {
                    const bool Lane = FMath::Abs(X-FMath::GridSnap(X,StepX))>32.;
                    Put(TEXT("WorksFence"),FVector(X,Side*EdgeY,Lane?0.:PaveZ),Side>0?180.:0.,Unit,Rand.FRand(),139);
                }
                for (double Y=-EdgeY+2.;Y<EdgeY;Y+=4.)
                {
                    Put(TEXT("WorksFence"),FVector(Side*EdgeX,Y,0),Side*90.,Unit,Rand.FRand(),139);
                }
                Box(FVector(Side*EdgeX,0,.677),FVector(.533,EdgeY*2.,1.346));
                Box(FVector(0,Side*EdgeY,.677),FVector(EdgeX*2.,.533,1.346));
            }
        }

        void Services(int32 Rings)
        {
            // Buffered altitudes for traffic are on either side of the service links.
            for (int32 I=-Rings;I<=Rings;++I)
            {
                for (int32 J=-Rings;J<=Rings;++J)
                {
                    FRandomStream R(PCGHelpers::ComputeSeed(Owner->CitySeed+3167,I,J));
                    const double X = I*StepX;
                    const double Y = J*StepY;
                    if (I==1 && J==0)
                    {
                        Put(TEXT("AeroLink"),FVector(X+16.875,Y,63.18),90.,FVector(1.412,1.17,1.31),13.74f);
                    }
                    else if ((I!=0 || J!=0) && R.FRand()<.69f)
                    {
                        Put(TEXT("AeroLink"),FVector(X+(R.FRand()<.5f?-16.875:16.875),Y,R.FRand()<.45f?62.6:101.42),90.,
                            FVector(1.68,.89,.94),R.FRandRange(.1f,199.f));
                    }
                    if (I<Rings && R.FRand()<.374f && (J!=0 || I!=0))
                    {
                        Put(TEXT("AeroLink"),FVector(X+40.,Y+18.875,101.75),0.,FVector(1.899,1.13,1.07),R.FRandRange(.1f,199.f));
                    }
                }
            }
        }

        void Horizon(int32 Rings)
        {
            // A continuous neighbourhood eases into three coarser spatial scales behind rain.
            const int32 Outer = Rings+4;
            for (int32 I=-Outer;I<=Outer;++I)
            {
                for (int32 J=-Outer;J<Outer;++J)
                {
                    if (FMath::Abs(I)<=Rings && J>=-Rings-1 && J<=Rings) continue;
                    if (!Rings && I==1 && (J==-1 || J==0)) continue;
                    FRandomStream R(PCGHelpers::ComputeSeed(Owner->CitySeed+497,I,J));
                    for (int32 Part : {-1,1})
                    {
                        const FVector Centre(StepX*I+17.*Part,(J+.5)*StepY+R.FRandRange(-4.f,4.f),0.);
                        const double High = R.FRandRange(119.f,293.f);
                        const double Wide = R.FRandRange(1.062f,1.581f);
                        const double Deep = R.FRandRange(1.27f,2.43f);
                        const int32 Kind = R.RandRange(0,5);
                        Put(TEXT("Embankment"),Centre,0,FVector(.997,1.,R.FRandRange(.89f,1.526f)),R.FRandRange(.1f,131.689f));
                        Put(Variant(TEXT("Distant"),Kind),Centre,0,FVector(Wide,Deep,High/180.),R.FRandRange(1.f,135.f));
                        if (R.FRand()<.272f)
                        {
                            const double Z = R.FRandRange(43.f,91.f);
                            Put(Kind==4?TEXT("Ribbon0"):TEXT("Ribbon1"),Centre+FVector(0,0,Z),0,FVector(Wide,Deep,1.57),R.FRandRange(.1f,31.99f));
                        }
                        if (R.FRand()<.21f)
                            Put(TEXT("Blade"),Centre+FVector(1.,-Deep*10.-.72,63.),180,FVector(8.04,4.,9.34),R.FRandRange(.1f,63.99f));
                        if (Kind==2 && High>192.)
                            Put(TEXT("Spire"),Centre+FVector(0,0,High+2.27),0,FVector(1.31),R.FRand());
                    }
                }
            }
            for (int32 I=-18;I<=18;++I)
            {
                for (int32 J=-18;J<=18;++J)
                {
                    if (FMath::Abs(I)*65.<(Outer+1)*StepX && FMath::Abs(J)*65.<(Outer+.57)*StepY) continue;
                    FRandomStream R(PCGHelpers::ComputeSeed(Owner->CitySeed-337,I,J));
                    if (R.FRand()<.138f) continue;
                    const FVector Pos(65.*I+R.FRandRange(-7.f,7.f),65.*J+R.FRandRange(-7.f,7.f),0.);
                    const double H = R.FRandRange(.422f,1.626f)+.299*FMath::Sin(Pos.Y*.0131)*FMath::Sin(Pos.X*.022);
                    const double W = R.FRandRange(1.314f,2.26f);
                    const double D = R.FRandRange(.996f,2.183f);
                    if (FMath::Abs(Pos.X-40.)<W*10.+6.) continue;
                    Put(Variant(TEXT("Distant"),R.RandRange(0,5)),Pos,R.FRandRange(-14.f,14.f),FVector(W,D,H),R.FRandRange(1.f,199.f));
                }
            }
            FRandomStream Fog(Owner->CitySeed+501);
            for (int32 N=0;N<38;++N)
            {
                const FVector Bank(Fog.FRandRange(-477.f,477.f),Fog.FRandRange(-432.f,432.f),Fog.FRandRange(137.f,323.f));
                Put(TEXT("FogBank"),Bank,Fog.FRandRange(-177.f,177.f),
                    FVector(Fog.FRandRange(.75f,2.31f),1,Fog.FRandRange(.33f,1.39f)),Fog.FRandRange(1.f,228.f));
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
            auto Tile = [&](int32 Count, int32 Key=INDEX_NONE)
            {
                // Always draw both values. Repainting one shop must leave all
                // the later placements, fixture ages and clock offsets intact.
                const float Value = R.RandRange(0,Count-1)+R.FRandRange(.01f,.99f);
                return Key==INDEX_NONE ? Value : float(Key)+FMath::Frac(Value);
            };
            int32 Bay=INDEX_NONE;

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
                Bay = N + (Frame.GetLocation().Y>0?12:0);
            }
            const double Cx = Frame.GetLocation().X;
            const double Cy = Frame.GetLocation().Y;
            const bool Alley = !Hero && FMath::Abs(Cx)<2.1 && FMath::Abs(Cy)<31.;
            const bool Narrow = FMath::Abs(Frame.GetRotation().GetAxisY().X)>.5 ?
                FMath::Abs(FMath::GridSnap(Cx,StepX)-Cx)<2.1 : FMath::Abs(FMath::GridSnap(Cy,StepY)-Cy)>29.;
            if (Alley)
            {
                static constexpr int32 Lanes[2][5] = { {1,0,6,5,7}, {5,4,7,2,3} };
                const int32 Gate = FMath::Clamp(FMath::FloorToInt((FMath::Abs(Cy)-7.5)/4.55),0,4);
                Type = Lanes[Cx>0?0:1][Gate];
            }
            const int32 FloorStyle = R.RandRange(0,2);
            const int32 Storey = Narrow ? 1 : FloorStyle;
            const int32 Hood = R.RandRange(0,5);
            const bool Kitchen = Type==0 || Type==5 || Type==7;
            const bool Canopy = Kitchen || (Type!=4 && R.FRand()<.64f);
            const double Setback = Canopy ? .13 : .046;
            Put(Variant(TEXT("Shop"),Type),P(0,0,0),Yaw,FVector(W,1,1),FRandomStream(Seed+124).FRandRange(.052f,15.924f));
            if (Kitchen)
            {
                Owner->SteamSockets.Add(P(-1.76,.02,1.543)*100.);
                if (Close && (Hero || Alley || (Seed&3)!=0))
                {
                    // Match the recess, burner and chairs in architecture.counter.
                    Owner->Kitchens.Emplace(FRotator(0,Yaw+90.,0),P(-1.391,-.592,.101)*100.,FVector(1.,W,1.));
                    if (!Narrow && (Hero || (Seed&7)==3))
                    {
                        const bool NearCamera = Hero && Cy<0 && Cx< -12. && Cx> -16.;
                        if (NearCamera || (Seed&1))
                        {
                            const double Seat = NearCamera || (Seed&2) ? .56 : -.19;
                            Owner->Diners.Emplace(FRotator(0,Yaw-90.,0),P(Seat,.705,.829)*100.);
                        }
                    }
                }
                Box(P(-.42,.478,.481),FVector(3.47*W,.982,.958),Yaw);
            }
            // The overhang and the precipitation mask use the same profile.
            // Uncovered windows still have a recess behind the shop plane.
            static constexpr double Projection[6] = {1.6,1.31,1.03,1.23,1.55,.986};
            const double Depth = Canopy ? Projection[Hood] : .032;
            const FVector A = P(-2.471,-2.75,0.)*100.;
            const FVector B = P(2.471,Depth,0.)*100.;
            Owner->Shelters.Emplace(FMath::Min(A.X,B.X),FMath::Min(A.Y,B.Y),FMath::Max(A.X,B.X),FMath::Max(A.Y,B.Y));
            if (Canopy)
            {
                Put(Variant(TEXT("Awning"),Hood),P(0,0,3.024),Yaw,FVector(W,1,1),0,123);
                // See Tools/shelter.py. The rivulet breaks over the stitched hem.
                const double Drop = Depth*(Hood%3 ? .338 : .229);
                Owner->DripSockets.Add(P(.37,Depth+.018,3.024-Drop-.179)*100.);
            }
            // On the tracking shot each of the 24 shops gets its own family.
            // The lower blades occupy distinct slots modulo 32. Offsetting
            // by an odd number of pages keeps all four faces per bay unique.
            static constexpr int32 Names[24] = {
                23,1,19,28,16,6,20,27,12,18,11,14, 8,0,3,15,29,21,24,5,4,9,22,26
            };
            static constexpr int32 SignsAlongStreet[24] = {
                14,99,15,82,24,109,71,5,65,106,91,40, 58,76,51,52,92,17,107,6,54,96,68,30
            };
            static constexpr int32 ShopMarks[24] = {
                46,49,8,50,41,35,33,13,17,31,32,36, 10,45,54,21,39,1,47,60,5,62,57,23
            };
            auto Lettering = [&](int32 Row)
            {
                if (Hero) return (SignsAlongStreet[Bay]+(Bay%2 ? 96 : 32)*Row)%128;
                // Elsewhere the selector still chooses the tile. Vary
                // chassis separately so adjacent ads share neither outline nor age.
                return int32((uint32(Seed)>>(4+Row*5))&127u);
            };
            auto Chassis = [](int32 Graphic)
            {
                if (Graphic<64) return TEXT("Blade");
                const int32 Page=(Graphic-64)/8;
                return (Page==0 || Page==7 || Page==4) ? TEXT("BladeArc") : TEXT("BladeStep");
            };
            const float Heading = Tile(32,Hero ? Names[Bay] : INDEX_NONE);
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
            const bool Blade = Hero || (R.FRand()<(Narrow?.558f:.76f));
            const double X = R.FRandRange(1.51f,2.17f);
            if (Blade)
            {
                const int32 Stack = R.RandRange(1,3);
                const double Offset = Narrow ? .659 : (Storey==1 ? .88 : 1.54);
                const double First = R.FRandRange(5.775f,7.142f);
                for (int32 J=0;J<Stack;++J)
                {
                    const double H = First+4.934*J;
                    Put(TEXT("Arm"),P(X,Offset-.221,H),Yaw,Unit,0,131);
                    const int32 Face=Lettering(J);
                    Put(Chassis(Face),P(X,Offset+.604,H),Yaw-90.+R.FRandRange(-2.f,2.f),
                        FVector(R.FRandRange(.855f,1.17f)*(Narrow?.58:1.),1.,R.FRandRange(.88f,1.02f)),
                        Tile(64,Hero?Face%64:INDEX_NONE),219,R.FRandRange(-.54f,.54f));
                }
            }
            if (R.FRand()<.78f)
            {
                const int32 Mark=Hero?ShopMarks[Bay]:int32(uint32(Seed)>>26);
                Put(Mark>=32?TEXT("CrestCoin"):TEXT("Crest"),P(-1.99,.998,R.FRandRange(3.064f,4.964f)),
                    Yaw-90.,FVector(.83,.81,.85),Tile(32,Hero?Mark%32:INDEX_NONE),154);
            }
            if (R.FRand()<.71f)
            {
                const double Stretch=R.FRandRange(.69f,1.27f);
                const int32 Face=Lettering(3);
                Put(Chassis(Face),P(-1.393,Storey==1?.493:1.264,R.FRandRange(10.f,14.47f)),Yaw,
                    FVector(W*1.33,1.,Stretch),Tile(64,Hero?Face%64:INDEX_NONE),243);
            }
            if (Close)
            {
                if (Kitchen)
                {
                    for (int32 J=0;J<4;++J)
                    {
                        const int32 Tint = (Hood+Number)%3;
                        const double Height=2.068+.061*FMath::Sin(J*2.);
                        const double Span=.944+.07*FMath::Cos(J*9.+Hood);
                        const int32 Stamp=(FMath::FloorToInt(Heading)+J*3)%16;
                        const float Stain=float(.528+.424*FMath::Sin(Hood+J*4.1));
                        Put(Variant(TEXT("Lantern"),Tint),P(-1.82+J*.822,1.102,Height),Yaw+9.*FMath::Cos(Number+J*1.2),
                            FVector(Span,Span,(2.586-Height)/.563),Stamp+Stain,80);
                    }
                    Put(TEXT("Board"),P(1.918,.831,.01),Yaw-13.,Unit,Heading,61);
                }
                else if (Type==4 || Type==2)
                {
                    const int32 N = Type==4 ? 2 : 1;
                    for (int32 J=0;J<N;++J)
                    {
                        const double V = Type==4 ? -1.571+J*1.037 : 1.3;
                        const float Stock = Tile(32);
                        Put(Variant(TEXT("Vend"),(Number+J)%3),P(V,.507,.01),Yaw,Unit,Stock,101);
                        Put(TEXT("CasePane"),P(V,.507,.01),Yaw,Unit,Stock,74);
                        Box(P(V,.493,.897),FVector(.981,.944,1.79),Yaw);
                    }
                    Put(TEXT("Crates"),P(-.115,.693,.008),Yaw+7.,Unit,0,61);
                    Owner->SteamSockets.Add(P(.59,1.652,.068)*100.);
                }
                else
                {
                    if (Number%3==1 && !Narrow) Put(TEXT("Bicycle"),P(-.98,2.573,0),Yaw+11.,Unit,0,73,-1.);
                    Put(TEXT("Board"),P(1.575,.813,.0),Yaw+R.FRandRange(-19.f,17.f),Unit,Tile(32),64);
                    if (R.FRand()<.4f) Put(TEXT("Crates"),P(-1.566,.482,.01),Yaw,Unit,0,64);
                }
            }
            if (Close && !Narrow)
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
            if ((Hero && Number%3==1) || (!Hero && !Narrow && R.FRand()<.137f))
            {
                const int32 Design = Kitchen ? 0 : (Type%2)+1;
                const double Size = Hero?.799:.727;
                Put(Variant(TEXT("Marquee"),Design),P(-1.22,2.012,Kitchen?5.09:6.683),Yaw+90.,
                    FVector(Size),Tile(8),148);
            }
            if (!Hero && !Narrow && (Number==1 || Number==4))
            {
                Pool(P(.164,1.537,3.728),Kitchen?Sodium:(Type==4 || Number==4?Skylight:Rose),
                    Kitchen?508.f:656.f,9.412f,.351f,1.254f,63.f,1.014f);
            }
            if (Hero)
            {
                const FColor Tone = Kitchen ? Sodium : (Type==4 ? Skylight : (Type==2 ? WarmWhite : CoolWhite));
                Pool(P(-.29,.842,2.351),Tone,Kitchen ? 197.f:141.f,5.9f,.212f,1.743f,78.f,.74f,Canopy,Yaw);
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
            Tower(C,Half,R,R.RandRange(0,7),Density>.118f);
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
                    Bays.Add({FTransform(Heading,Centre*100.),Width,PCGHelpers::ComputeSeed(Seed,Face,B),B,Hero,Close});
                }
            }
        }

        void Frontages()
        {
            UPCGPointArrayData* Row = Layout.Layer(TEXT("Bays"),TEXT("ShopFronts"),Bays.Num());
            auto Frames = Row->GetTransformValueRange();
            auto Max = Row->GetBoundsMaxValueRange();
            auto Min = Row->GetBoundsMinValueRange();
            auto Seeds = Row->GetSeedValueRange();
            auto Density = Row->GetDensityValueRange();
            for (int32 I=0;I<Bays.Num();++I)
            {
                const FBay& Slot = Bays[I];
                Frames[I] = Slot.Frame;
                Max[I] = FVector(Slot.Width*50.,121.,1878.);
                Min[I] = FVector(-Slot.Width*50.,-155.,0.);
                Seeds[I] = Slot.Seed;
                Density[I] = Slot.Hero ? 1.f : (Slot.Close ? .79f : .39f);
            }
            for (int32 I=0;I<Row->GetNumPoints();++I)
            {
                FTransform F = Frames[I];
                F.ScaleTranslation(.01);
                Shop(F,Max[I].X*.02,Seeds[I],Density[I]>.97f,Density[I]>.61f,Bays[I].Number);
            }
            UE_LOG(LogTemp,Display,TEXT("ASTRA_FRONTAGES bays=%d"),Bays.Num());
        }

        void Build()
        {
            const int32 Rings = Owner->DistrictRings;
            Put(TEXT("Skydome"),FVector::ZeroVector,0.,FVector(5.));
            Put(TEXT("Overrun"),FVector::ZeroVector);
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
            UPCGPointArrayData* Plots = Layout.Layer(TEXT("Plots"),TEXT("BuildingFootprints"),(2*Rings+1)*(2*Rings+2)*4);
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
                        Transforms[N] = FTransform(C*100.);
                        Max[N] = Half*100.;
                        Min[N] = -Half*100.;
                        Seeds[N] = PCGHelpers::ComputeSeed(Owner->CitySeed,I*5+A,J*5+B);
                        Densities[N] = FMath::Clamp(1.f-static_cast<float>(C.Size2D())/278.f,.1f,1.f);
                        ++N;
                    }
                }
            }
            for (int32 Plot=0;Plot<Plots->GetNumPoints();++Plot)
            {
                Lot(FTransform(Transforms[Plot].GetLocation()*.01),Max[Plot]*.01,Seeds[Plot],Densities[Plot]);
            }

            EastGate();
            SkyGallery();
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
            Frontages();
            Horizon(Rings);
            Line(Rings);
            Services(Rings);
            if (Rings) Perimeter(Rings);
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
