#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"

class UMaterialParameterCollection;

#include "CHCyberspaceColorFillController.generated.h"

/**
 * Drives the cyberspace look as Jules flies toward the housing server:
 * far away the world is black and phosphor-green, and color fills in as
 * distance to the server shrinks. Bind a Material Parameter Collection
 * (or a post-process material) to the two output names below.
 *
 * Place this component on the cyberspace pawn, or on a level actor, and
 * assign ServerAnchor to the server volume in the digital campus.
 */
UCLASS(ClassGroup = (CollegeHacker), meta = (BlueprintSpawnableComponent))
class COLLEGEHACKER_API UCHCyberspaceColorFillController : public UActorComponent
{
	GENERATED_BODY()

public:
	UCHCyberspaceColorFillController();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Actor or empty volume marking the housing server. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cyberspace")
	TObjectPtr<AActor> ServerAnchor;

	/** At or beyond this distance (cm), the look is fully desaturated / green. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cyberspace", meta = (ClampMin = "100.0"))
	float FarDesaturateDistance = 80000.0f;

	/** At or inside this distance (cm), color is fully filled in. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cyberspace", meta = (ClampMin = "10.0"))
	float NearFullColorDistance = 2500.0f;

	/** Optional extra fill used when the digital world coalesces into the minigame. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cyberspace", meta = (ClampMin = "0.0", ClampMax = "1.0"))
	float CoalesceOverride = -1.0f;

	/** How fast the displayed fill eases toward the target, in alpha-per-second. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cyberspace", meta = (ClampMin = "0.01"))
	float FillInterpSpeed = 1.6f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cyberspace")
	FLinearColor PhosphorGreen = FLinearColor(0.05f, 0.85f, 0.28f, 1.0f);

	/**
	 * Optional MPC that materials can read.
	 * Scalar "ColorFill" (0 = black/green, 1 = full color).
	 * Vector "PhosphorTint".
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cyberspace")
	TObjectPtr<UMaterialParameterCollection> ParameterCollection;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cyberspace")
	FName ColorFillParamName = TEXT("ColorFill");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Cyberspace")
	FName PhosphorTintParamName = TEXT("PhosphorTint");

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Cyberspace")
	void SetServerAnchor(AActor* NewAnchor);

	/** Pass 0..1 to force a coalesce; pass a negative value to return to distance-based fill. */
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Cyberspace")
	void SetCoalesceOverride(float OverrideAlpha);

	UFUNCTION(BlueprintPure, Category = "College Hacker|Cyberspace")
	float GetColorFill() const { return ColorFill; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|Cyberspace")
	float GetDistanceToServer() const;

protected:
	virtual void BeginPlay() override;

	void PushParameters() const;

	/** 0 = desaturated phosphor, 1 = fully filled color. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Cyberspace")
	float ColorFill = 0.0f;
};
