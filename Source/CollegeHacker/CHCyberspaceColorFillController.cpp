#include "CHCyberspaceColorFillController.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"

UCHCyberspaceColorFillController::UCHCyberspaceColorFillController()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = true;
}

void UCHCyberspaceColorFillController::BeginPlay()
{
	Super::BeginPlay();
	PushParameters();
}

void UCHCyberspaceColorFillController::TickComponent(const float DeltaTime, const ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	float TargetFill = 0.0f;
	if (CoalesceOverride >= 0.0f)
	{
		TargetFill = FMath::Clamp(CoalesceOverride, 0.0f, 1.0f);
	}
	else
	{
		const float Distance = GetDistanceToServer();
		const float Span = FMath::Max(1.0f, FarDesaturateDistance - NearFullColorDistance);
		TargetFill = 1.0f - FMath::Clamp((Distance - NearFullColorDistance) / Span, 0.0f, 1.0f);
	}

	ColorFill = FMath::FInterpTo(ColorFill, TargetFill, DeltaTime, FillInterpSpeed);
	PushParameters();
}

void UCHCyberspaceColorFillController::SetServerAnchor(AActor* NewAnchor)
{
	ServerAnchor = NewAnchor;
}

void UCHCyberspaceColorFillController::SetCoalesceOverride(const float OverrideAlpha)
{
	CoalesceOverride = OverrideAlpha;
}

float UCHCyberspaceColorFillController::GetDistanceToServer() const
{
	const AActor* Owner = GetOwner();
	if (Owner == nullptr || ServerAnchor == nullptr)
	{
		return FarDesaturateDistance;
	}
	return FVector::Dist(Owner->GetActorLocation(), ServerAnchor->GetActorLocation());
}

void UCHCyberspaceColorFillController::PushParameters() const
{
	UWorld* World = GetWorld();
	if (World == nullptr || ParameterCollection == nullptr)
	{
		return;
	}

	UKismetMaterialLibrary::SetScalarParameterValue(World, ParameterCollection, ColorFillParamName, ColorFill);
	UKismetMaterialLibrary::SetVectorParameterValue(World, ParameterCollection, PhosphorTintParamName, PhosphorGreen);
}
