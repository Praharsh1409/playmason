#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "RidgeMode.generated.h"

UCLASS()
class ARidgeHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

UCLASS()
class ARidgeMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ARidgeMode();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    int32 Stage = 0;
    float Range = 0;
    float MessageTime = 0;
    FString Message;
    FVector Goal() const;
private:
    class ACharacter* Ranger = nullptr;
    class ACharacter* Climber = nullptr;
    class ACameraActor* Camera = nullptr;
    void StartAt(int32 Checkpoint);
    void Interact();
    void Reload();
    void RunTest(float DeltaSeconds);
    void TakeShot(const FString& Label);
    FString TestDir;
    FString Slot;
    float Clock = 0;
    float Heading = 0;
    float FootDistance = 0;
    float PeakSpeed = 0;
    float FootTravel = 0;
    float LastStride = 0;
    int32 TestStep = 0;
    TArray<float> Times;
    TArray<FString> Events;
};
