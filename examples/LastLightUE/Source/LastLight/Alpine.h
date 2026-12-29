#pragma once
#include "CoreMinimal.h"

class ACharacter;
namespace Alpine
{
    double Trail(double X);
    double Ground(double X, double Y);
    FVector At(double X, double Offset = 0);
    void Build(UWorld* World);
    void Outfit(ACharacter* Hiker, bool bRescuer);
    void Pose(ACharacter* Hiker);
}
