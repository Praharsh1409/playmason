#include "RidgeMode.h"
#include "Alpine.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundWave.h"
#include "UnrealClient.h"
#include "ProceduralMeshComponent.h"
#include "EngineUtils.h"
#include "Kismet/KismetSystemLibrary.h"

ARidgeMode::ARidgeMode()
{
    PrimaryActorTick.bCanEverTick = true;
    DefaultPawnClass = nullptr;
    HUDClass = ARidgeHUD::StaticClass();
}

static void Cue(UWorld* World, const TCHAR* Path, float Volume)
{
    if (auto* Wave = LoadObject<USoundWave>(nullptr, Path))
        UGameplayStatics::PlaySound2D(World,Wave,Volume);
}

void ARidgeMode::BeginPlay()
{
    Super::BeginPlay();
    UWorld* World = GetWorld();
    FParse::Value(FCommandLine::Get(), TEXT("RidgeTest="),TestDir);
    Slot = TestDir.IsEmpty() ? TEXT("LastLightRescue") : TEXT("LastLightAutomated");
    if (!TestDir.IsEmpty())
    {
        IFileManager::Get().MakeDirectory(*TestDir,true);
        UGameplayStatics::DeleteGameInSlot(Slot,0);
    }
    Alpine::Build(World);
    for (FString Map : {TEXT("snow_02_diff_8k"),TEXT("snow_02_nor_dx_8k"),TEXT("snow_02_rough_8k")})
    {
        auto* Tex = LoadObject<UTexture2D>(nullptr,*(TEXT("/Game/Ridge/")+Map+TEXT(".")+Map));
        if (Tex)
        {
            Tex->SetForceMipLevelsToBeResident(600);
            UE_LOG(LogTemp,Display,TEXT("RIDGE %s %d x %d"), *Map,Tex->GetSizeX(),Tex->GetSizeY());
        }
    }
    FActorSpawnParameters Params;
    Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    Ranger = World->SpawnActor<ACharacter>(ACharacter::StaticClass(),Alpine::At(0)+FVector(0,0,100),FRotator::ZeroRotator,Params);
    Climber = World->SpawnActor<ACharacter>(ACharacter::StaticClass(),Alpine::At(6400,-210)+FVector(0,0,100),FRotator(0,180,0),Params);
    Alpine::Outfit(Ranger,true);
    Alpine::Outfit(Climber,false);
    Climber->SpawnDefaultController();
    auto* PC = World->GetFirstPlayerController();
    PC->Possess(Ranger);
    Camera = World->SpawnActor<ACameraActor>();
    auto* Lens = Camera->GetCameraComponent();
    Lens->bConstrainAspectRatio = false;
    Lens->SetFieldOfView(76);
    Lens->PostProcessSettings.bOverride_VignetteIntensity = true;
    Lens->PostProcessSettings.VignetteIntensity = .32f;
    PC->SetViewTarget(Camera);
    StartAt(0);
    if (auto* Wind = LoadObject<USoundWave>(nullptr,TEXT("/Game/Ridge/wind.wind")))
    {
        Wind->bLooping = true;
        UGameplayStatics::PlaySound2D(World,Wind,.8f);
    }
}

FVector ARidgeMode::Goal() const
{
    if (Stage == 0) return Alpine::At(3200,210);
    if (Stage == 1) return Alpine::At(6400,-210);
    return Alpine::At(0);
}

void ARidgeMode::StartAt(int32 Checkpoint)
{
    Stage = Checkpoint;
    MessageTime = 0;
    FootDistance = 0;
    Heading = Stage==2 ? 180.f : 0.f;
    for (auto* Actor : {Ranger,Climber}) Actor->GetCharacterMovement()->StopMovementImmediately();
    Ranger->SetActorLocationAndRotation(Alpine::At(Stage*3200)+FVector(0,0,98),FRotator(0,Heading,0));
    Climber->SetActorLocationAndRotation(Alpine::At(6400,-210)+FVector(0,0,98),FRotator(0,180,0));
    Camera->SetActorLocation(Ranger->GetActorLocation() + FRotator(0,Heading,0).RotateVector(FVector(-375,48,141)));
}

void ARidgeMode::Interact()
{
    if (Stage==3)
    {
        StartAt(0);
        Events.Add(TEXT("restart"));
        return;
    }
    if (Stage == 2 && Range <= 165 && FVector::Dist2D(Ranger->GetActorLocation(),Climber->GetActorLocation()) >= 320)
    {
        Message = TEXT("Wait for your partner");
        MessageTime = 2;
        return;
    }
    if (Range>165)
    {
        Message = TEXT("Get closer to the marker");
        MessageTime = 1.5f;
        return;
    }
    if (Stage<2)
    {
        TArray<uint8> Bytes = {76,76,1,static_cast<uint8>(Stage+1)};
        if (!UGameplayStatics::SaveDataToSlot(Bytes,Slot,0))
        {
            Message = TEXT("Checkpoint write failed");
            MessageTime = 3;
            return;
        }
        Message = TEXT("Checkpoint saved");
        MessageTime = 2;
    }
    else UGameplayStatics::DeleteGameInSlot(Slot,0);
    Events.Add(Stage==0 ? TEXT("relay") : Stage==1 ? TEXT("climber") : TEXT("complete"));
    ++Stage;
    Cue(GetWorld(),TEXT("/Game/Ridge/signal.signal"),1);
}

void ARidgeMode::Reload()
{
    TArray<uint8> Bytes;
    if (UGameplayStatics::LoadDataFromSlot(Bytes,Slot,0) && Bytes.Num()==4 &&
        Bytes[0]==76 && Bytes[1]==76 && Bytes[2]==1 && (Bytes[3]==1 || Bytes[3]==2))
    {
        StartAt(Bytes[3]);
        Message = TEXT("Checkpoint restored");
        Events.Add(TEXT("reload"));
    }
    else Message = TEXT("No checkpoint saved");
    MessageTime = 2;
}

void ARidgeMode::Tick(float DT)
{
    Super::Tick(DT);
    if (!Ranger || !Camera) return;
    auto* PC = GetWorld()->GetFirstPlayerController();
    Clock += DT;
    MessageTime -= DT;
    const FVector P = Ranger->GetActorLocation();
    Range = FVector::Dist2D(Goal(),P);
    if (PC->WasInputKeyJustPressed(EKeys::Escape)) UKismetSystemLibrary::QuitGame(this,PC,EQuitPreference::Quit,false);
    if (PC->WasInputKeyJustPressed(EKeys::R)) { Reload(); return; }
    if (PC->WasInputKeyJustPressed(EKeys::E)) Interact();
    if (!TestDir.IsEmpty()) RunTest(DT);
    const float Sign = Stage==2 ? -1.f : 1.f;
    const double Side = P.Y-Alpine::Trail(P.X);
    float Forward = float(PC->IsInputKeyDown(EKeys::W))-float(PC->IsInputKeyDown(EKeys::S));
    float Strafe = float(PC->IsInputKeyDown(EKeys::D))-float(PC->IsInputKeyDown(EKeys::A));
    bool Run = PC->IsInputKeyDown(EKeys::LeftShift);
    if (!TestDir.IsEmpty())
    {
        const auto Delta = Goal()-P;
        Forward = TestStep>0 && TestStep<=6 ? FMath::Clamp(float(Delta.X*Sign/120.),-1.f,1.f) : 0;
        Strafe = FMath::Clamp(float((Goal().Y-Alpine::Trail(Goal().X)-Side)*Sign/110.),-1.f,1.f);
        if (!Forward) Strafe = 0;
        Run = Range>550 && Stage!=2;
    }
    if ((P.X>6450 && Forward*Sign>0) || (P.X<0 && Forward*Sign<0)) Forward = 0;
    if ((Side>307 && Strafe*Sign>0) || (Side<-307 && Strafe*Sign<0)) Strafe = 0;
    if (Stage==3) Forward = Strafe = 0;
    const double Tangent = .501 * FMath::Cos(P.X * PI / 3200.);
    // Follow the trail at both walking and running speeds. Cross-trail input stays independent.
    const FVector Direction = FVector(Forward,Strafe + Tangent*Forward,0) * Sign;
    Ranger->GetCharacterMovement()->MaxWalkSpeed = Run ? 450 : 185;
    Ranger->AddMovementInput(Direction.GetSafeNormal(), FMath::Min(float(Direction.Size()),1.f));
    if (Stage==2)
    {
        const FVector Escort = Alpine::At(P.X+40,FMath::Clamp(Side-130.,-290.,290.));
        const FVector Offset = Escort - Climber->GetActorLocation();
        Climber->GetCharacterMovement()->MaxWalkSpeed = FMath::Min(515., Offset.Size2D()*5.);
        if (Offset.Size2D() > 6.) Climber->AddMovementInput(Offset.GetSafeNormal2D(),1,true);
    }
    Alpine::Pose(Ranger);
    Alpine::Pose(Climber);
    float Speed = Ranger->GetVelocity().Size2D();
    PeakSpeed = FMath::Max(PeakSpeed,Speed);
    FootDistance += Speed*DT;
    if (FootDistance > (Speed>250 ? 142 : 79))
    {
        Cue(GetWorld(),TEXT("/Game/Ridge/step.step"),.7f);
        FootDistance = 0;
    }
    const auto Mesh = Ranger->GetMesh();
    const float Stride = Mesh->GetSocketTransform(TEXT("foot_l"),RTS_Component).GetLocation().Z;
    if (Speed>80) FootTravel += FMath::Abs(Stride-LastStride);
    LastStride = Stride;
    if (Stage<3)
    {
        const float Desired = Stage==2 ? 180.f : 0.f;
        Heading = FMath::FInterpConstantTo(Heading,Desired,DT,155);
        const FRotator Yaw(0,Heading+Tangent*29,0);
        const FVector Back = Yaw.RotateVector(FVector(-460,56,143));
        const FVector View = FMath::VInterpTo(Camera->GetActorLocation(),P+Back,DT,9);
        const FVector Focus = P + Yaw.RotateVector(FVector(445,134,1));
        Camera->SetActorLocationAndRotation(View,(Focus-View).Rotation());
    }
}

void ARidgeHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* Mode = Cast<ARidgeMode>(GetWorld()->GetAuthGameMode());
    if (!Mode || !Canvas) return;
    const float S = Canvas->SizeX/1280.f;
    const float Bottom = Canvas->SizeY-70*S;
    FLinearColor Ink(.009f,.02f,.032f,.83f), Amber(1,.42f,.065f);
    DrawRect(Ink,30*S,32*S,353*S,91*S);
    DrawRect(Amber,30*S,32*S,4*S,91*S);
    DrawText(TEXT("LAST LIGHT    /    ECHO RIDGE"),Amber,51*S,46*S,GEngine->GetMediumFont(),1.04f*S);
    const TCHAR* Labels[] = {TEXT("Activate relay"),TEXT("Find climber"),TEXT("Escort to shelter"),TEXT("Rescue complete")};
    DrawText(Labels[Mode->Stage],FLinearColor::White,50*S,74*S,GEngine->GetLargeFont(),1.44f*S);
    if (Mode->Stage<3)
    {
        const FVector Marker = Project(Mode->Goal()+FVector(0,0,232));
        const float X = FMath::Clamp(float(Marker.X),60*S,Canvas->SizeX-60*S);
        const float Y = FMath::Clamp(float(Marker.Y),138*S,Bottom-104*S);
        DrawRect(Ink,X-40*S,Y,80*S,33*S);
        DrawText(FString::Printf(TEXT("%02d m"),FMath::CeilToInt(Mode->Range/100)),Amber,X-23*S,Y+5*S,GEngine->GetMediumFont(),1.28f*S);
    }
    DrawRect(Ink,30*S,Bottom,618*S,41*S);
    DrawText(TEXT("WASD  Move     Shift  Run     E  Interact     R  Reload     Esc  Quit"),FLinearColor::White,44*S,Bottom+10*S,GEngine->GetMediumFont(),1.12f*S);
    FString Prompt;
    if (Mode->Stage==3) Prompt = TEXT("Both hikers safe    /    E   New rescue");
    else if (Mode->MessageTime>0) Prompt = Mode->Message;
    else if (Mode->Range<=165) Prompt = TEXT("E    ")+FString(Labels[Mode->Stage]);
    if (!Prompt.IsEmpty())
    {
        DrawRect(Ink,Canvas->SizeX*.5f-190*S,Bottom-85*S,380*S,50*S);
        DrawText(Prompt,FLinearColor::White,Canvas->SizeX*.5f-165*S,Bottom-71*S,GEngine->GetMediumFont(),1.2f*S);
    }
}

void ARidgeMode::TakeShot(const FString& Label)
{
    FScreenshotRequest::RequestScreenshot(FPaths::Combine(TestDir,Label+TEXT(".png")),true,false);
}

void ARidgeMode::RunTest(float DT)
{
    if (Clock>130)
    {
        UE_LOG(LogTemp,Error,TEXT("RIDGE timeout at %d distance %.1f location %s"),TestStep,Range,*Ranger->GetActorLocation().ToString());
        FPlatformMisc::RequestExitWithStatus(false,1);
        return;
    }
    if (Clock<4) return;
    if (int32(Clock*0.2f) != int32((Clock-DT)*0.2f))
    {
        UE_LOG(LogTemp,Display,TEXT("RIDGE step=%d player=%s partner=%s"),TestStep,
            *Ranger->GetActorLocation().ToString(),*Climber->GetActorLocation().ToString());
    }
    Times.Add(DT*1000);
    const auto P = Ranger->GetActorLocation();
    switch(TestStep)
    {
        case 0:
            Interact();
            if (Stage==0 && MessageTime>0) { Events.Add(TEXT("early")); ++TestStep; }
            break;
        case 1:
            if (P.X>1140) { TakeShot(TEXT("ridge")); ++TestStep; }
            break;
        case 2:
            if (Range<100) { Interact(); ++TestStep; }
            break;
        case 3:
            if (Range<110) { Interact(); ++TestStep; }
            break;
        case 4:
            if (P.X<5940) { Reload(); ++TestStep; }
            break;
        case 5:
            if (P.X<1280 && Stage==2) { TakeShot(TEXT("escort")); ++TestStep; }
            break;
        case 6:
            if (Range<165 && FVector::Dist2D(P,Climber->GetActorLocation()) < 320)
            {
                Interact();
                TakeShot(TEXT("complete"));
                ++TestStep;
            }
            break;
        case 7:
            if (FScreenshotRequest::IsScreenshotRequested()) break;
            Interact();
            ++TestStep;
            break;
        case 8:
        {
            int32 Triangles = 0;
            int32 Largest = 0;
            int32 TimberSections = 0;
            int32 RockSections = 0;
            int32 WindowSections = 0;
            for (TActorIterator<AActor> It(GetWorld()); It; ++It)
            {
                TInlineComponentArray<UProceduralMeshComponent*> Parts(*It);
                for (auto* Mesh : Parts)
                {
                    if (const FProcMeshSection* Section = Mesh->GetProcMeshSection(0))
                    {
                        int32 Count = Section->ProcIndexBuffer.Num()/3;
                        Triangles += Count;
                        Largest = FMath::Max(Largest, Count);
                        const FString Material = GetNameSafe(Mesh->GetMaterial(0));
                        TimberSections += Material == TEXT("M_LodgeTimber");
                        RockSections += Material == TEXT("M_SnowboundRock");
                        WindowSections += Material == TEXT("M_LodgeGlass");
                    }
                }
            }
            Times.Sort();
            FString Summary = FString::Printf(TEXT("events=%s frames=%d median_ms=%.2f p95_ms=%.2f max_ms=%.2f speed_cm_s=%.2f foot_cm=%.2f"),
                *FString::Join(Events,TEXT(",")),Times.Num(),Times[Times.Num()/2],Times[Times.Num()*95/100],Times.Last(),PeakSpeed,FootTravel);
            Summary += FString::Printf(TEXT(" triangles=%d largest=%d"),Triangles,Largest);
            Summary += FString::Printf(TEXT(" timber_sections=%d rock_sections=%d window_sections=%d"),
                TimberSections, RockSections, WindowSections);
            for (FString MapRole : {TEXT("diff"),TEXT("nor_dx"),TEXT("rough")})
            {
                FString Name = TEXT("snow_02_")+MapRole+TEXT("_8k");
                auto* Map = LoadObject<UTexture2D>(nullptr,*(TEXT("/Game/Ridge/")+Name+TEXT(".")+Name));
                if (!Map) continue;
                int32 Missing = FMath::Max(0,Map->GetNumMips()-Map->GetNumResidentMips());
                Summary += FString::Printf(TEXT(" %s=%dx%d"),*MapRole,Map->GetSizeX()>>Missing,Map->GetSizeY()>>Missing);
            }
            UE_LOG(LogTemp,Display,TEXT("RIDGE %s"),*Summary);
            FFileHelper::SaveStringToFile(Summary,*FPaths::Combine(TestDir,TEXT("route.txt")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
            ++TestStep;
            FPlatformMisc::RequestExit(false);
            break;
        }
    }
}
