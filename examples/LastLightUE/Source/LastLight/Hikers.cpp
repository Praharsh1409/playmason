#include "Alpine.h"
#include "Animation/AnimSingleNodeInstance.h"
#include "Animation/BlendSpace.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"

namespace Alpine
{
// Quilted shells follow the animated skeleton. Local Z runs between the two bones.
static void Garment(ACharacter* Actor, FName From, FName To, FVector Radius, FLinearColor Tint,
                    int Seams = 0, FVector Offset = FVector::ZeroVector, float Square = 1.f)
{
    auto* Part = NewObject<UProceduralMeshComponent>(Actor);
    Part->SetupAttachment(Actor->GetRootComponent());
    Part->ComponentTags = {From, To};
    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Part->RegisterComponent();
    TArray<FVector> Points, Normals;
    TArray<FVector2D> UV;
    TArray<int32> Triangles;
    auto Shape = [Square](double X) { return FMath::Sign(X)*FMath::Pow(FMath::Abs(X),Square); };
    constexpr int Sides = 40;
    int Rings = Seams ? 64 : 24;
    for (int I=0; I<=Rings; ++I)
    {
        double T = double(I)/Rings;
        double Z = Shape(FMath::Sin((T-.5)*PI));
        double Profile = FMath::Pow(FMath::Max(0.,1.-FMath::Pow(FMath::Abs(Z),4.)),.25);
        double Quilt = Seams ? 1.-.067*FMath::Pow(FMath::Abs(FMath::Cos(T*PI*Seams)),10.) : 1.;
        for (int J=0; J<=Sides; ++J)
        {
            double Angle = 2*PI*J/Sides;
            double Fold = Seams ? .015*FMath::Sin(Angle*7+T*33)+.012*FMath::Sin(Angle*12-T*12) : 0.;
            double R = Profile * (Quilt+Fold);
            Points.Add(Offset + Radius * FVector(R*Shape(FMath::Cos(Angle)),R*Shape(FMath::Sin(Angle)),Z));
            UV.Add(FVector2D(double(J)/Sides,T));
            const int K = Points.Num()-1;
            if (I && J) Triangles.Append({K-Sides-2,K,K-Sides-1,K-Sides-2,K-1,K});
        }
    }
    for (int K=0; K<Points.Num(); ++K)
    {
        int Ring = K/(Sides+1), A = K%(Sides+1);
        FVector U = Points[Ring*(Sides+1)+(A+1)%Sides]-Points[Ring*(Sides+1)+(A+Sides-1)%Sides];
        FVector V = Points[FMath::Min(Ring+1,Rings)*(Sides+1)+A]-Points[FMath::Max(Ring-1,0)*(Sides+1)+A];
        Normals.Add(Ring==0 ? -FVector::UpVector : Ring==Rings ? FVector::UpVector : (U^V).GetSafeNormal());
    }
    Part->CreateMeshSection(0,Points,Triangles,Normals,UV,{}, {},false);
    auto* Fabric = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Ridge/M_Fabric.M_Fabric"));
    auto* Mat = UMaterialInstanceDynamic::Create(Fabric,Part);
    Mat->SetVectorParameterValue(TEXT("Tint"),Tint);
    Part->SetMaterial(0,Mat);
}

void Outfit(ACharacter* Hiker, bool bRescuer)
{
    auto* Skeleton = Hiker->GetMesh();
    Skeleton->SetSkeletalMesh(LoadObject<USkeletalMesh>(nullptr,
        TEXT("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple")));
    Skeleton->SetRelativeLocationAndRotation(FVector(0,0,-90), FRotator(0,-90,0));
    Skeleton->SetVisibility(false);
    Skeleton->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
    auto* Locomotion = LoadObject<UBlendSpace>(nullptr,
        TEXT("/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run.BS_Idle_Walk_Run"));
    check(Locomotion);
    Skeleton->PlayAnimation(Locomotion,true);
    UE_LOG(LogTemp,Display,TEXT("RIDGE gait %s range %.1f"),*Locomotion->GetBlendParameter(1).DisplayName,Locomotion->GetBlendParameter(1).Max);
    Hiker->GetCapsuleComponent()->SetCapsuleSize(34,90);
    Hiker->GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
    auto* Movement = Hiker->GetCharacterMovement();
    Movement->bRunPhysicsWithNoController = true;
    Movement->SetMovementMode(MOVE_Walking);
    Movement->bOrientRotationToMovement = true;
    Movement->MaxAcceleration = 720;
    Movement->BrakingDecelerationWalking = 850;
    Movement->GroundFriction = 4;
    Movement->RotationRate = FRotator(0,420,0);
    Hiker->bUseControllerRotationYaw = false;

    using C = FLinearColor;
    const C Shell = bRescuer ? C(.83f,.064f,.009f) : C(.009f,.3f,.54f);
    const C Black(.012f,.018f,.024f), Navy(.031f,.05f,.072f), Tape(.74f,.78f,.72f);
    Garment(Hiker,"pelvis","neck_01",{20,28,37},Shell,9);
    Garment(Hiker,"neck_01","neck_01",{19,20,11},Shell,3,{0,0,-5});
    Garment(Hiker,"head","head",{12,12,15},Black,0,{0,0,6});
    Garment(Hiker,"head","head",{14,14,9},C(.97f,.34f,.014f),0,{0,0,15});
    Garment(Hiker,"head","head",{14.5,14.5,1.7},Black,0,{0,0,10});
    Garment(Hiker,"head","head",{3,5,3},Black,0,{13,0,14});
    Garment(Hiker,"head","head",{5,13,5},C(.013f,.072f,.103f),0,{10,0,7},.58f);
    Garment(Hiker,"spine_03","spine_03",{14,22,31},Navy,5,{-22,0,4},.56f);
    Garment(Hiker,"spine_03","spine_03",{6,18,18},Black,0,{-33,0,1},.6f);
    Garment(Hiker,"spine_03","spine_03",{10,24,7},Shell,0,{-25,0,30},.7f);
    Garment(Hiker,"spine_03","spine_03",{8,23,7},Black,0,{-26,0,-20},.65f);
    Garment(Hiker,"spine_03","spine_03",{1,3,10},Tape,0,{-39,0,1},.4f);
    Garment(Hiker,"spine_03","spine_03",{1,10,3},Tape,0,{-39,0,1},.4f);
    for (int Side : {-1,1})
    {
        auto Bone = [Side](const TCHAR* Base){ return FName(*(FString(Base)+(Side<0 ? TEXT("_l") : TEXT("_r")))); };
        Garment(Hiker,Bone(TEXT("upperarm")),Bone(TEXT("lowerarm")),{11,11,22},Shell,6);
        Garment(Hiker,Bone(TEXT("lowerarm")),Bone(TEXT("hand")),{9,9,19},Shell,4);
        Garment(Hiker,Bone(TEXT("hand")),Bone(TEXT("hand")),{7,6,10},Black,0,{0,0,-3});
        Garment(Hiker,Bone(TEXT("thigh")),Bone(TEXT("calf")),{12,11,29},Navy,4);
        Garment(Hiker,Bone(TEXT("calf")),Bone(TEXT("foot")),{10,10,27},Navy,5);
        auto Foot = Bone(TEXT("foot"));
        Garment(Hiker,Foot,Foot,{16,8,8},Black,0,{6,0,-4},.62f);
        Garment(Hiker,Foot,Foot,{16.5,8.3,1.4},C(.063f,.056f,.05f),0,{6,0,-11},.5f);
        Garment(Hiker,Foot,Foot,{9,8.6,1.4},Shell,0,{-1,0,1.5},.64f);
        Garment(Hiker,Bone(TEXT("upperarm")),Bone(TEXT("lowerarm")),{11.65,11.65,1.5},Tape,0,{0,0,4});
        Garment(Hiker,"spine_03","spine_03",{21,2,30},Black,0,{0,Side*15.,5});
        Garment(Hiker,"spine_03","spine_03",{10.5,2,8},Black,0,{-25,Side*13.,30});
        Garment(Hiker,"spine_03","spine_03",{3,1.5,20},Navy,0,{-37,Side*13.,0});
        Garment(Hiker,"spine_03","spine_03",{3,2,2},Tape,0,{-37,Side*13.,11});
        Garment(Hiker,"spine_03","spine_03",{6,6,15},C(.08f,.12f,.16f),0,{-20,Side*22.,-3});
        Garment(Hiker,"spine_03","spine_03",{5,5,3},Black,0,{-20,Side*22.,12});
        Garment(Hiker,"spine_03","spine_03",{9,1.8,2},Black,0,{-21,Side*27.,-2});
        Garment(Hiker,"spine_03","spine_03",{2,4,1.2},Tape,0,{-36,Side*12.,-20});
    }
}

void Pose(ACharacter* Hiker)
{
    auto* Mesh = Hiker->GetMesh();
    Mesh->GetSingleNodeInstance()->SetBlendSpacePosition(FVector(0,Hiker->GetVelocity().Size2D(),0));
    TInlineComponentArray<UProceduralMeshComponent*> Parts(Hiker);
    for (auto* Part : Parts)
    {
        FVector A = Mesh->GetSocketLocation(Part->ComponentTags[0]);
        FVector B = Mesh->GetSocketLocation(Part->ComponentTags[1]);
        FQuat Orientation = Hiker->GetActorQuat();
        if (!A.Equals(B)) Orientation = FQuat::FindBetweenNormals(FVector::UpVector,(B-A).GetSafeNormal());
        else if (Part->ComponentTags[0] == TEXT("foot_l") || Part->ComponentTags[0] == TEXT("foot_r"))
        {
            // Align a planted boot to the local slope. Blend out as it lifts.
            const FVector Forward = Hiker->GetActorForwardVector();
            const FVector Toe = A + Forward*21, Heel = A - Forward*9;
            const double Front = Ground(Toe.X,Toe.Y), Back = Ground(Heel.X,Heel.Y);
            const double Plant = Back + .3*(Front-Back) + 12.5;
            const double Influence = FMath::Clamp(1.-(A.Z-Plant)/10.,0.,1.);
            A.Z = FMath::Lerp(A.Z,Plant,Influence);
            B = A;
            Orientation *= FRotator(Influence*FMath::RadiansToDegrees(FMath::Atan2(Front-Back,30.)),0,0).Quaternion();
        }
        Part->SetWorldLocationAndRotation((A+B)*.5,Orientation);
    }
}
}
