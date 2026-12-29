#include "Alpine.h"
#include "ProceduralMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkyLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"

namespace Alpine
{
double Trail(double X)
{
    return 510 * FMath::Sin(X * PI / 3200);
}

double Noise(double X, double Y, double Scale)
{
    return FMath::PerlinNoise2D(FVector2D(X / Scale + 7.87, Y / Scale + 2.94));
}

double Ground(double X, double Y)
{
    const double D = FMath::Abs(Y - Trail(X));
    const double Bank = FMath::Clamp((D - 250) / 1000, 0., 1.);
    return X * .085 + 37 * FMath::Sin(X / 510) + Noise(X, Y, 185) * 8
        + Bank * Bank * (160 + Noise(X, Y, 510) * 270 + Noise(X, Y, 85) * 38);
}

FVector At(double X, double Offset)
{
    const double Y = Trail(X) + Offset;
    return FVector(X, Y, Ground(X, Y));
}

using Color = FLinearColor;
const Color Snow(.76f,.86f,.98f);
const Color Bark(.105f,.045f,.021f);
const Color Steel(.035f,.05f,.061f);
const Color Rescue(.95f,.105f,.012f);

struct Surface
{
    TArray<FVector> Points, Normals;
    TArray<FVector2D> UV;
    TArray<FProcMeshTangent> Tangents;
    TArray<int32> Indices;
    TArray<Color> Paint;

    void Vertex(FVector P, FVector N, Color C)
    {
        Points.Add(P);
        Normals.Add(N);
        UV.Add(FVector2D(P.X, P.Y) / 420);
        Tangents.Emplace(FVector::VectorPlaneProject(FVector::ForwardVector, N).GetSafeNormal(), false);
        Paint.Add(C);
    }

    void Quad(int A, int B, int C, int D)
    {
        Indices.Append({A,C,B, A,D,C});
    }

    void Face(FVector A, FVector B, FVector C, FVector D, Color Tint)
    {
        const FVector UAxis = (B - A).GetSafeNormal();
        const FVector Normal = (UAxis ^ (C - A)).GetSafeNormal();
        const FVector VAxis = (UAxis ^ Normal).GetSafeNormal();
        int I = Points.Num();
        for (FVector P : {A,B,C,D})
        {
            Vertex(P, Normal, Tint);
            UV.Last() = FVector2D(P | UAxis, P | VAxis) / 180.;
            Tangents.Last() = FProcMeshTangent(UAxis, true);
        }
        Quad(I,I+1,I+2,I+3);
    }

    void Block(FVector P, FVector Extent, Color Tint, FRotator Rotation = FRotator::ZeroRotator)
    {
        const auto X = Rotation.RotateVector(FVector(Extent.X,0,0));
        const auto Y = Rotation.RotateVector(FVector(0,Extent.Y,0));
        const auto Z = Rotation.RotateVector(FVector(0,0,Extent.Z));
        for (int S : {-1,1})
        {
            Face(P+Z*S-X-Y*S,P+Z*S+X-Y*S,P+Z*S+X+Y*S,P+Z*S-X+Y*S,Tint);
            Face(P+X*S-Y-Z*S,P+X*S+Y-Z*S,P+X*S+Y+Z*S,P+X*S-Y+Z*S,Tint);
            Face(P+Y*S-Z-X*S,P+Y*S+Z-X*S,P+Y*S+Z+X*S,P+Y*S-Z+X*S,Tint);
        }
    }

    void Commit(AActor* Owner, UMaterialInterface* Material, bool Collision = false)
    {
        if (Indices.IsEmpty()) return;
        auto* Mesh = NewObject<UProceduralMeshComponent>(Owner);
        if (!Owner->GetRootComponent()) Owner->SetRootComponent(Mesh);
        Mesh->RegisterComponent();
        Mesh->SetCollisionEnabled(Collision ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
        Mesh->CreateMeshSection_LinearColor(0, Points, Indices, Normals, UV, Paint, Tangents, Collision, false);
        Mesh->SetMaterial(0, Material);
        UE_LOG(LogTemp, Display, TEXT("RIDGE mesh %s triangles=%d"), *GetNameSafe(Material), Indices.Num()/3);
    }
};

static void Terrain(AActor* Owner, UMaterialInterface* SnowMat, UMaterialInterface* AlpineMat)
{
    // A 15 by 20 cm grid follows the trail. Use coarser terrain beyond the valley.
    Surface Valley;
    for (int I=0; I<=640; ++I)
    {
        for (int J=0; J<=240; ++J)
        {
            double X = I * 15. - 1600, Y = J * 20. - 2400;
            FVector N(Ground(X-3,Y)-Ground(X+3,Y), Ground(X,Y-3)-Ground(X,Y+3), 6);
            Valley.Vertex(FVector(X,Y,Ground(X,Y)), N.GetSafeNormal(), Snow);
            int A = I*241+J;
            if (I && J) Valley.Quad(A-242,A-1,A,A-241);
        }
    }
    Valley.Commit(Owner, SnowMat, true);
    Surface Peaks;
    auto Mountain = [](double X, double Y)
    {
        double R = FMath::Max(FMath::Abs(X-3200)*.53, FMath::Abs(Y));
        double Amplitude = FMath::Clamp((R-1700)/13000., 0., 1.);
        double H = -500 + FMath::Clamp(X, -1000., 7000.) * .08;
        double Scale = 9800;
        for (int K=0; K<8; ++K)
        {
            H += Amplitude * Scale * (.64 - FMath::Abs(Noise(X,Y,Scale))) * .57;
            Scale *= .51;
        }
        return H;
    };
    for (int I=0; I<=500; ++I)
    {
        for (int J=0; J<=500; ++J)
        {
            double X = (I-250)*210., Y = (J-250)*210.;
            double Z = Mountain(X,Y);
            FVector N(Mountain(X-86,Y)-Mountain(X+86,Y),Mountain(X,Y-86)-Mountain(X,Y+86),172);
            N.Normalize();
            float Weight = FMath::Clamp(float((N.Z-.85)*8 + .7*Noise(X,Y,345) + Z/22500.), 0.f, 1.f);
            Peaks.Vertex(FVector(X,Y,Z),N,FMath::Lerp(Color(.082f,.085f,.098f),Snow,Weight));
            int A = I*501+J;
            if (I && J) Peaks.Quad(A-502,A-1,A,A-501);
        }
    }
    Peaks.Commit(Owner, AlpineMat);
}

static void Fir(Surface& Mesh, FRandomStream& Random, FVector Origin, double H, int Count)
{
    const FVector Up = FVector::UpVector;
    Mesh.Block(Origin + Up * (.37*H), FVector(.014*H,.014*H,.44*H), Bark);
    for (int I=0; I<Count; ++I)
    {
        double T = double(I)/Count;
        double Angle = I*2.39996 + Random.FRand()*.44;
        FVector Out(FMath::Cos(Angle),FMath::Sin(Angle),0);
        FVector Right(-Out.Y,Out.X,0);
        double Length = H * (.18 * (1-T) + .016) * Random.FRandRange(.73f,1.24f);
        FVector Base = Origin + Up * H * (.13 + T*.86);
        FVector Tip = Base + Out*Length + Up*Length*(T*.68-.37);
        Color Needle = Color(.016f,.048f,.027f)*Random.FRandRange(.5f,1.35f);
        for (int J=0; J<6; ++J)
        {
            double F = J / 6.;
            FVector Mid = FMath::Lerp(Base,Tip,F) - Up * Length * FMath::Sin(F*PI)*.09;
            for (int Sign : {-1,1})
            {
                FVector End = Mid + (Out*.36 + Right*Sign*(1-F)*.36 - Up*Random.FRandRange(.01f,.21f))*Length;
                FVector Edge = Right * (Length*.067);
                FVector Cap = Up * (Length*.045 + 1);
                Mesh.Face(Mid-Edge,End-Edge*.36,End+Edge*.45,Mid+Edge,Needle);
                Mesh.Face(Mid,End,End-Up*Length*.014,Mid-Up*Length*.12,Needle);
                for (int Twig=0; Twig<4; ++Twig)
                {
                    FVector Root = FMath::Lerp(Mid,End,Twig*.22);
                    FVector Point = Root + Length*(Out*.16 + Right*Sign*.12 - Up*Random.FRandRange(.02f,.17f));
                    Mesh.Face(Root-Edge*.47,Point,Point+Edge*.04,Root+Edge*.47,Needle);
                }
                if (Random.FRand() < .74f)
                    Mesh.Face(Mid-Edge*.8+Cap,End+Cap*.16,End+Edge*.32+Cap*.18,Mid+Edge*.82+Cap,Snow*Random.FRandRange(.55f,1.f));
            }
        }
    }
}

static void Crag(Surface& Mesh, FVector Center, double Size, int Steps)
{
    int First = Mesh.Points.Num();
    // An even number of repeats also closes the half-frequency snow UV seam.
    const double Tiles = 2 * FMath::Max(1, FMath::RoundToInt(PI*Size/150.));
    for (int I=0; I<=Steps; ++I)
    {
        double Pitch = FMath::Lerp(-1.24, PI*.5, double(I)/Steps);
        for (int J=0; J<=Steps*2; ++J)
        {
            double Yaw = PI * J/Steps;
            FVector N(FMath::Cos(Pitch)*FMath::Cos(Yaw), FMath::Cos(Pitch)*FMath::Sin(Yaw), FMath::Sin(Pitch));
            FVector P = N * Size + Center;
            double Grain = Noise(P.X+P.Y,P.Z,5);
            double Strata = FMath::Abs(FMath::Sin((P.Z + .29*P.Y + .07*P.X)*.15 + Grain*.4));
            double Rough = Noise(P.X+P.Z,P.Y,130)*.29 + Noise(P.Y,P.Z,52)*.12 + Noise(P.X,P.Z,11)*.04
                + (.016*Strata+.014*Grain)*(1.-FMath::Max(N.Z,0.));
            FVector V = Center + N * FVector(1,.8,.91) * Size * (1+Rough);
            float Cap = FMath::Clamp(float((N.Z + Rough + Grain*.16 - .52)*14),0.f,1.f);
            int A = First + I*(Steps*2+1) + J;
            FVector Facet = N + FVector(Noise(P.X,P.Y,22),Noise(P.Y,P.Z,13),Noise(P.X,P.Z,50))*(.56-.38*Cap);
            Mesh.Vertex(V,Facet.GetSafeNormal(),Color(1,1,1,Cap));
            Mesh.UV.Last() = FVector2D(Tiles*J/(Steps*2)+Center.X/353., -Pitch*Size/150.+Center.Y/247.);
            const FVector Tangent = FVector::VectorPlaneProject(FVector(-FMath::Sin(Yaw), FMath::Cos(Yaw), 0),
                                                               Facet.GetSafeNormal());
            Mesh.Tangents.Last() = FProcMeshTangent(Tangent.GetSafeNormal(), true);
            if (I && J) Mesh.Quad(A-2*Steps-2,A-2*Steps-1,A,A-1);
        }
    }
}

static void Lodge(Surface& M, Surface& Timber, Surface& Roof, Surface& Glass)
{
    const FVector Base(-750,0,-72);
    // Broad boards with consistent UV density and thinner dark gaps between runs.
    const Color WoodTint(.9f,.88f,.84f);
    M.Block(Base+FVector(0,0,163),FVector(317,365,164),Bark);
    M.Block(Base+FVector(0,0,6),FVector(326,372,18),Steel);
    for (int I=0; I<34; ++I)
    {
        const double W = I<18 ? 364 : (34-I)*23;
        const float Tint = .8f + .04f*(I%5);
        Timber.Block(Base+FVector(0,0,I*19),FVector(320+I%2*1.6,W,9.38),WoodTint*Tint);
    }
    for (int S : {-1,1})
    {
        FRotator Tilt(0,0,39.5*S);
        M.Block(Base+FVector(0,207*S,461),FVector(398,277,14), Steel, Tilt);
        Roof.Block(Base+FVector(0,207*S,485),FVector(402,280,13), Snow, Tilt);
        M.Block(Base+FVector(326,S*187,165),FVector(7,75,78), Steel);
        for (int C : {-1,1})
            for (int R : {-1,1})
                Glass.Block(Base+FVector(334,S*187+34*C,165+34*R), FVector(3,31,31),Color(1,.37f,.064f));
        M.Block(Base+FVector(338,S*187,85),FVector(13,88,5),Snow);
        Timber.Block(Base+FVector(338,S*187,246),FVector(13,88,5),WoodTint);
        M.Block(Base+FVector(332,S*65,115),FVector(12,7,119),Steel);
        M.Block(Base+FVector(320,S*352,177),FVector(10,11,181),Steel);
    }
    M.Block(Base+FVector(339,0,240),FVector(38,83,7),Snow);
    for (int I=0; I<4; ++I)
        Timber.Block(Base+FVector(357+I*31,0,67-I*14),FVector(16,92,9),WoodTint*.73f);
    M.Block(Base+FVector(330,0,108),FVector(12,61,115),Steel);
    Timber.Block(Base+FVector(344,0,112),FVector(5,54,107),WoodTint*.71f);
    M.Block(Base+FVector(354,39,109),FVector(5,11,3),Steel);
    M.Block(Base+FVector(0,145,575),FVector(32,33,150), Steel);
}

void Build(UWorld* World)
{
    auto* Owner = World->SpawnActor<AActor>();
    auto* Natural = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Ridge/M_Alpine.M_Alpine"));
    auto* Powder = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Ridge/M_Snow.M_Snow"));
    auto* Rock = LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/PlayMason/SnowboundRock/M_SnowboundRock.M_SnowboundRock"));
    auto* Timber = LoadObject<UMaterialInterface>(nullptr,
        TEXT("/Game/PlayMason/LodgeTimber/M_LodgeTimber.M_LodgeTimber"));
    auto* Glass = LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Ridge/M_LodgeGlass.M_LodgeGlass"));
    Terrain(Owner, Powder, Natural);
    FRandomStream Random(297);
    for (int Cell=0; Cell<10; ++Cell)
    {
        Surface Trees;
        for (int N=0; N<10; ++N)
        {
            double X = Cell*1000 - 1800 + Random.FRand()*1000;
            double D = Random.FRandRange(790,1850) * (N%2==0 ? 1 : -1);
            FVector Origin = At(X,D);
            if (X < 0 && FMath::Abs(Origin.Y)<630) continue;
            Fir(Trees,Random,Origin,Random.FRandRange(580,1330),FMath::Abs(D)<1120 ? 110 : 43);
        }
        Trees.Commit(Owner,Natural);
        Surface Rocks;
        for (int N=0; N<9; ++N)
        {
            double X = Cell*1000 - 1750 + Random.FRand()*1000;
            double D = Random.FRandRange(550,1350) * (N%2==0 ? 1 : -1);
            if (X<0) continue;
            Crag(Rocks, At(X,D), Random.FRandRange(95,360), N==1 ? 165 : FMath::Abs(D)<860 ? 90 : 38);
        }
        Rocks.Commit(Owner,Rock ? Rock : Natural);
    }
    Surface Props, Cladding, Roof, Panes;
    Lodge(Props, Cladding, Roof, Panes);
    Cladding.Commit(Owner,Timber ? Timber : Natural);
    Roof.Commit(Owner,Powder);
    Panes.Commit(Owner,Glass ? Glass : Natural);
    for (int X=450; X<6600; X+=650)
    {
        FVector P = At(X, 352);
        Props.Block(P+FVector(0,0,94),FVector(3,3,106),Steel);
        Props.Block(P+FVector(0,34,176),FVector(2,35,20), Rescue);
        Props.Block(P+FVector(0,36,175),FVector(2.5,33,3), Snow);
    }
    FVector Relay = At(3200,210);
    Props.Block(Relay+FVector(0,0,75),FVector(32,36,87), Rescue);
    Props.Block(Relay+FVector(-34,0,112),FVector(4,29,21),Steel);
    Props.Block(Relay+FVector(0,0,166),FVector(36,40,5),Snow);
    for (int I=0; I<7; ++I)
        Props.Block(Relay+FVector(-33,0,42+I*5),FVector(2,23,1),Steel);
    Props.Block(Relay+FVector(-39,0,115),FVector(1,18,8),Color(.05f,.33f,.38f));
    for (int I=0; I<4; ++I)
        Props.Block(Relay+FVector(-39,-16+I*10,98),FVector(1,3,2),I==0 ? Rescue : Snow);
    Props.Block(Relay+FVector(0,0,250),FVector(3,3,110),Steel);
    Props.Block(Relay+FVector(0,0,360),FVector(9,9,15),Rescue);
    Props.Commit(Owner,Natural);

    auto* Sun = World->SpawnActor<ADirectionalLight>();
    auto* Dir = CastChecked<UDirectionalLightComponent>(Sun->GetLightComponent());
    Dir->SetMobility(EComponentMobility::Movable);
    Sun->SetActorRotation(FRotator(-22,137,0));
    Dir->SetIntensity(5.f);
    Dir->SetLightColor(Color(1,.675f,.43f));
    Dir->SetAtmosphereSunLight(true);
    Dir->SetDynamicShadowDistanceMovableLight(12000);
    auto* Sky = NewObject<USkyAtmosphereComponent>(Owner);
    Sky->RegisterComponent();
    auto* Fill = World->SpawnActor<ASkyLight>()->GetLightComponent();
    Fill->SetMobility(EComponentMobility::Movable);
    Fill->SetRealTimeCapture(true);
    Fill->SetIntensity(.94f);
    auto* Fog = World->SpawnActor<AExponentialHeightFog>()->GetComponent();
    Fog->SetFogDensity(.036f);
    Fog->SetFogHeightFalloff(.045f);
    Fog->SetFogInscatteringColor(Color(.50f,.65f,.89f));
}
}
