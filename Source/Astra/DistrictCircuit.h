#pragma once

#include "CoreMinimal.h"

namespace MarketRoutes
{
    struct FLanePose
    {
        FVector Pos;
        double Yaw;
        bool Turn;
    };

    /** A route goes around one or several blocks, always making the near-side turn. The
     * opposing carriageway uses the adjacent band, with its own turn pattern and lights. */
    struct FRound
    {
        double West, East, North, South;
        double Run, Vertical, Half, Length, Radius, Quadrant;

        FRound(double A, double B, double Y, double OffsetX=2.469, double OffsetY=1.947, double R=4.817)
            : West(A+OffsetX), East(B-OffsetX), North(Y+OffsetY), South(Y+64.-OffsetY), Radius(R), Quadrant(R * UE_DOUBLE_HALF_PI)
        {
            Run = East-West-2.*Radius;
            Vertical = South-North-2.*Radius;
            Half = Run+Vertical+2.*Quadrant;
            Length = 2.*Half;
        }

        FLanePose At(double S) const
        {
            if (S>=Length) S-=Length;
            if (S<0.) S+=Length;
            const bool Inbound = S>=Half;
            if (Inbound) S-=Half;
            const double Sign = Inbound ? -1. : 1.;
            const double Yaw = Inbound ? 180. : 0.;
            const double Wall = Inbound ? West : East;
            const double Kerb = Inbound ? North : South;
            const double Far = Inbound ? South : North;
            if (S<Run)
                return {FVector(Wall+Sign*(S-Run-Radius),Kerb,.004),Yaw,false};
            S-=Run;
            if (S<Quadrant)
            {
                const double A=S/Radius;
                return {FVector(Wall+Sign*Radius*(FMath::Sin(A)-1.),Kerb+Sign*Radius*(FMath::Cos(A)-1.),.004),
                    Yaw-FMath::RadiansToDegrees(A),true};
            }
            S-=Quadrant;
            if (S<Vertical)
                return {FVector(Wall,Kerb-Sign*(S+Radius),.004),Yaw-90.,false};
            const double A=(S-Vertical)/Radius;
            return {FVector(Wall+Sign*Radius*(FMath::Cos(A)-1.),Far+Sign*Radius*(1.-FMath::Sin(A)),.004),
                Yaw-90.-FMath::RadiansToDegrees(A),true};
        }
    };
}
