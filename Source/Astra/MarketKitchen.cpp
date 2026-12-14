#include "CityMotion.h"
#include "RainDistrict.h"
#include "RainLife.h"
#include "Misc/CommandLine.h"

namespace Counter
{
    // The local X axis of GuestGrip runs from the fingers to the chopstick
    // tips. The bowl and the guest's chin move in the same leaning frame.
    void Bite(FCityMotion& City,const FTransform& Body,int32 I,float Fabric)
    {
        const double T=City.T;
        const double Cycle=FMath::Frac(T/(5.72+.697*FMath::Sin(I*.838))+I*.3716);
        const double Lift=FMath::SmoothStep(.128,.398,Cycle)*(1.-FMath::SmoothStep(.548,.83,Cycle));
        const double Draw=FMath::SmoothStep(.393,.493,Cycle);
        const double Gather=FMath::SmoothStep(.088,.17,Cycle);
        const FVector Broth(.325,-.061,.461);
        const FVector Stir=Broth+FVector(.024*FMath::Cos(T*4.75),.027*FMath::Sin(T*4.75),-.005);
        const FVector Tip=FMath::Lerp(Stir,FVector(.225,-.014,.62),Lift)+FVector(.019,0.,.039)*(4.*Lift*(1.-Lift));
        const FVector Axis=FMath::Lerp(FVector(.017,-.813,-.581),FVector(-.632,-.764,-.096),Lift).GetSafeNormal();
        const FQuat Palm=FRotationMatrix::MakeFromXZ(Axis,FVector::UpVector).ToQuat();
        const FVector Grip=Tip-Axis*.147;
        const FVector Wrist=Grip+Palm.RotateVector(FVector(-.044,-.025,-.019));
        City.Place(TEXT("GuestGrip"),FTransform(Palm,Grip)*Body,Fabric);

        // Solve the two bones in the plane of the wrist and outward elbow,
        // preserving both lengths even when the hand reverses at the mouth.
        const FVector Shoulder(.073,.19,.514);
        const FVector Span=Wrist-Shoulder;
        const double Reach=Span.Length();
        const FVector U=Span/Reach;
        const FVector Down(.117,.492,-1.);
        const FVector Bent=(Down-U*FVector::DotProduct(U,Down)).GetSafeNormal();
        constexpr double A=.271, B=.257;
        const double Along=(A*A-B*B+Reach*Reach)/(2.*Reach);
        const FVector Elbow=Shoulder+U*Along+Bent*FMath::Sqrt(FMath::Max(0.,A*A-Along*Along));
        auto Bone=[&](FName Key,const FVector& Start,const FVector& End)
        {
            const FQuat R=FRotationMatrix::MakeFromZX(End-Start,FVector::ForwardVector).ToQuat();
            City.Place(Key,FTransform(R,Start)*Body,Fabric);
        };
        Bone(TEXT("GuestUpper"),Shoulder,Elbow);
        Bone(TEXT("GuestFore"),Elbow,Wrist);

        // The noodles shorten from the bowl end on the last part of the lift.
        // Keep a stable instance below the broth between bites.
        const double Amount=Gather*(1.-Draw);
        const FVector Anchor=FMath::Lerp(Broth,Tip,1.-Amount);
        const FVector Line=Tip-Broth;
        const double Length=FMath::Clamp(Line.Length()*Amount,.002,.23);
        const FQuat Drape=FRotationMatrix::MakeFromZX(Line,-FVector::ForwardVector).ToQuat();
        const double Width=FMath::Clamp(Amount*2.,.02,1.);
        City.Place(TEXT("GuestNoodles"),FTransform(Drape,Draw<.993 ? Anchor : Broth,
            FVector(Width,Width,Length/.183))*Body,Fabric);

        static const bool bTrace=FParse::Param(FCommandLine::Get(),TEXT("CounterTrace"));
        if (bTrace && FVector::DistSquared(Body.GetLocation(),City.Camera)<9.)
        {
            const double MouthGap=(Tip-FVector(.225,-.014,.62)).Size();
            const double EndGap=(Tip-Grip-Palm.GetAxisX()*.147).Size();
            const double JointGap=FMath::Abs((Wrist-Elbow).Size()-B)+FMath::Abs((Shoulder-Elbow).Size()-A);
            UE_LOG(LogTemp,Display,TEXT("ASTRA_BITE t=%.3f seat=%d lift=%.4f reach=%.5f tip=%.6f mouth=%.5f joints=%.6f"),
                T,I,Lift,Reach,EndGap,MouthGap,JointGap);
        }
    }
}

// Cook space is in metres, facing local X. Pot centres are (+.612, +.389*bayWidthScale, 1.415).
void FCityMotion::Service()
{
    const auto& District = *Owner.District;
    if (bInit)
        UE_LOG(LogTemp,Display,TEXT("ASTRA_KITCHEN cooks=%d diners=%d"),District.Kitchens.Num(),District.Diners.Num());
    for (int32 I=0;I<District.Kitchens.Num();++I)
    {
        const FTransform& Slot = District.Kitchens[I];
        const FVector Base = Slot.GetLocation()*.01;
        const FQuat Facing = Slot.GetRotation();
        static const FName Heads[] = {TEXT("Baker0"),TEXT("Baker1"),TEXT("Baker2"),TEXT("Baker3"),TEXT("Baker4")};
        // Give the houses on the same block different hosts without touching the PCG stream.
        const int32 Host = Base.Y<0. && FMath::Abs(Base.X+16.)<1.5 ? 0 :
            (I*7+FMath::FloorToInt(FMath::Abs(Base.X*.3843+Base.Y*.756)))%5;
        const bool Masked = Host==1 || Host==3;
        const double Phase = .0437*Base.X + .1276*Base.Y + I*.791;
        const double Beat = T*(2.182+.246*FMath::Sin(Phase)) + Phase;
        const double Turn = FMath::Sin(T*.916+Phase);
        const double Breathe = FMath::Sin(T*1.831+Phase);
        const double Lift = FMath::SmoothStep(.69,.99,FMath::Sin(T*.813+Phase*.531));
        const float Fabric = float((I%2?3:5)+.5+.438*Turn);
        const FVector Offset(.011*Breathe,.015*Turn,.003*Breathe);
        auto P = [&](const FVector& Delta) { return Base+Facing.RotateVector(Delta); };
        const FQuat Coat = Facing*FRotator(-.37*Breathe,1.23*Turn,0.).Quaternion();
        Place(Masked?TEXT("Cook3"):TEXT("Cook0"),FTransform(Coat,P(Offset)),Fabric);
        const double Check=FMath::SmoothStep(.729,.981,FMath::Sin(T*.711+Phase*1.13));
        const FQuat Gaze=Facing*FRotator(-24.+9.5*Lift+3.7*Turn+14.*Check,
            16.+19.*Turn-11.*Check+3.*Breathe,3.2*Breathe).Quaternion();
        Place(Heads[Host],FTransform(Gaze,P(Offset+FVector(.155,.006,1.526))),1.07f+.381f*(I%3));
        const FVector Shoulder = P(Offset+FVector(.073,.187,1.407));
        const double Side = .389*Slot.GetScale3D().Y;
        const double Reach = 1.-.78*Lift;
        const FVector Hand = P(FVector(.452+.054*Reach*FMath::Cos(Beat),Side+.063*Reach*FMath::Sin(Beat),
            1.593+.016*FMath::Sin(Beat*1.97)+.104*Lift));
        const FVector Target = P(FVector(.612+.08*Reach*FMath::Cos(Beat-.519),Side+.08*Reach*FMath::Sin(Beat-.519),1.386+.094*Lift));
        const FVector Span = Hand-Shoulder;
        const FVector Down = Facing.RotateVector(FVector(0.,.229,-1.));
        const FVector Direction = Span.GetSafeNormal();
        const FVector Fold = (Down-Direction*FVector::DotProduct(Down,Direction)).GetSafeNormal();
        const FVector Elbow = Shoulder+.5*Span + Fold*FMath::Sqrt(FMath::Max(.001,.302*.302-Span.SizeSquared()*.25));
        auto Segment = [&](FName Key,const FVector& Start,const FVector& End,double Width)
        {
            const FVector Axis = End-Start;
            const FQuat R = FRotationMatrix::MakeFromZX(Axis,Facing.GetForwardVector()).ToQuat();
            Place(Key,FTransform(R,Start,FVector(1.,1.,Axis.Size()/Width)),1.47f);
        };
        Segment(TEXT("StirSleeve"),Shoulder,Elbow,.304);
        Segment(TEXT("StirWrist"),Elbow,Hand,.294);
        Segment(TEXT("Skimmer"),Hand,Target,.259);
    }
    for (int32 I=0;I<District.Diners.Num();++I)
    {
        const FTransform& Seat = District.Diners[I];
        const FVector Base = Seat.GetLocation()*.01;
        const FQuat Facing = Seat.GetRotation();
        const double Phase = T*(1.179+.231*FMath::Sin(I*3.781))+I*2.218;
        const double Lean = FMath::SmoothStep(-.32,.87,FMath::Sin(Phase));
        const FQuat R = Facing*FRotator(-5.9*Lean,2.841*FMath::Cos(Phase*.467),0.).Quaternion();
        const float Fabric = float((I*7+3)%9)+.131f+.111f*(I%7);
        Place(TEXT("GuestSeat"),FTransform(Facing,Base),Fabric);
        const FTransform Body(R,Base);
        Place(I%2?TEXT("Guest2"):TEXT("Guest0"),Body,Fabric);
        Counter::Bite(*this,Body,I,Fabric);
    }
}
