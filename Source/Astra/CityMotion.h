#pragma once

#include "CoreMinimal.h"

class ARainLife;
class UPointLightComponent;
class USpotLightComponent;
class UInstancedStaticMeshComponent;

/** Stable instance order lets TSR follow the previous pose of each separate moving part. */
struct FMovingSet
{
    UInstancedStaticMeshComponent* Mesh = nullptr;
    TArray<FTransform> Now;
    TArray<FTransform> Before;
    TArray<float> Livery;
    TArray<uint8> LampCodes;

    void Commit(ARainLife& Actor,FName Name);
};

/** All distances in metres and elapsed simulation time in seconds. */
struct FCityMotion
{
    explicit FCityMotion(ARainLife& Actor);
    void Step(float Dt);

    void Place(FName Key,const FVector& Position,const FRotator& Rot,float Style=0.f,const FVector& Size=FVector::OneVector);
    void Place(FName Key,const FTransform& Pose,float Style=0.f,int32 LampCode=INDEX_NONE);
    UPointLightComponent* Lamp(const FLinearColor& Color,float Reach,float Size,float Spread,float Volume,bool bSpot=false);
    void Rapid();
    void Fleet();
    void Street(float Dt);
    void Foot();
    void Service();
    bool RoadClear(const FVector& Crossing) const;

    ARainLife& Owner;
    TMap<FName,FMovingSet> Moving;
    TArray<FVector> Crossings;
    TSharedPtr<struct FRainRoads> Roads;
    TSharedPtr<struct FRainSky> Sky;
    TSharedPtr<struct FRainCrowd> Crowd;
    UPointLightComponent* Locomotive = nullptr;
    UPointLightComponent* LastCar = nullptr;
    double T = 0.;
    double LastNose = -1.;
    FVector Camera;
    bool bInit = true;
    int32 Mask = 15;
};
