#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "CHTypes.h"
#include "Misc/Optional.h"
#include "CHQTESequenceComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FCHQTEPromptStarted, int32, StepIndex, FCHQTEStep, Step);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FCHQTEPromptResolved, int32, StepIndex, ECHQTEPromptResult, Result, ECHQTEButton, Pressed);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FCHQTESequenceFinished, int32, PerfectOrGoodCount, int32, StepCount);

/**
 * Timed face-button QTE used by the Chapter 1 hat-chase fence sequence.
 * Load the default three-step chain (X jump, Y vault, B board kick) or
 * author a custom list of FCHQTEStep on the component.
 *
 * Attach to the prologue GameMode, the player pawn, or a level actor.
 * Feed button presses with NotifyButton from the player controller.
 */
UCLASS(ClassGroup = (CollegeHacker), meta = (BlueprintSpawnableComponent))
class COLLEGEHACKER_API UCHQTESequenceComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UCHQTESequenceComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "QTE")
	TArray<FCHQTEStep> Steps;

	/** Seconds of fade between a resolved step and the next window opening. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "QTE", meta = (ClampMin = "0.0"))
	float GapBetweenSteps = 0.18f;

	UPROPERTY(BlueprintAssignable, Category = "QTE|Events")
	FCHQTEPromptStarted OnPromptStarted;

	UPROPERTY(BlueprintAssignable, Category = "QTE|Events")
	FCHQTEPromptResolved OnPromptResolved;

	UPROPERTY(BlueprintAssignable, Category = "QTE|Events")
	FCHQTESequenceFinished OnSequenceFinished;

	UFUNCTION(BlueprintCallable, Category = "College Hacker|QTE")
	void LoadHatChaseFenceSequence();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|QTE")
	void StartSequence();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|QTE")
	void CancelSequence();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|QTE")
	void NotifyButton(ECHQTEButton Button);

	UFUNCTION(BlueprintPure, Category = "College Hacker|QTE")
	bool IsSequenceActive() const { return bSequenceActive; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|QTE")
	int32 GetCurrentStepIndex() const { return CurrentStepIndex; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|QTE")
	int32 GetHitCount() const { return HitCount; }

	/** True when jump, vault, and board kick were all Good or Perfect. */
	UFUNCTION(BlueprintPure, Category = "College Hacker|QTE")
	bool WasFullSuccess() const;

protected:
	virtual void BeginPlay() override;

	void OpenCurrentStep();
	void ResolveCurrentStep(ECHQTEPromptResult Result, ECHQTEButton Pressed);
	void AdvanceOrFinish();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "QTE|State")
	bool bSequenceActive = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "QTE|State")
	int32 CurrentStepIndex = INDEX_NONE;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "QTE|State")
	float ElapsedInStep = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "QTE|State")
	float GapRemaining = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "QTE|State")
	int32 HitCount = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "QTE|State")
	TArray<ECHQTEPromptResult> StepResults;

	/** Button latched during the early buffer, consumed when the window opens. */
	TOptional<ECHQTEButton> BufferedButton;
};
