#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CHTypes.h"
#include "CHHackMinigameManager.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FCHHackScoreChanged, int32, NewScore);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FCHHackVisualsDropped);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FCHHackRunFinished, FCHMinigameResult, Result);

/**
 * Owns the housing-server minigame: a countdown timer, a board of switches,
 * timed action prompts, a score, and a bonus-tier resolve when time runs out.
 *
 * This is a fictional HarborNet puzzle, not a real exploit. Switches and
 * QTE-style prompts are the entire verb set. Place one in the server level
 * (or spawn from the prologue GameMode).
 */
UCLASS(Blueprintable)
class COLLEGEHACKER_API ACHHackMinigameManager : public AActor
{
	GENERATED_BODY()

public:
	ACHHackMinigameManager();

	virtual void Tick(float DeltaTime) override;

	/** Length of a full run, in seconds. Default 90. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack|Timer", meta = (ClampMin = "10.0"))
	float TimeLimitSeconds = 90.0f;

	/** When remaining time falls to this, the "visuals drop" beat fires once. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack|Timer", meta = (ClampMin = "0.0"))
	float VisualsDropAtSeconds = 35.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack|Score", meta = (ClampMin = "1"))
	int32 MaxScore = 100;

	/** Score thresholds, inclusive, for Shower / Magazine / Egg / PetGecko. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack|Score")
	int32 ShowerScore = 40;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack|Score")
	int32 MagazineScore = 60;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack|Score")
	int32 GeckoEggScore = 75;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack|Score")
	int32 PetGeckoScore = 90;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack|Board")
	TArray<FCHSwitchState> Switches;

	UPROPERTY(BlueprintAssignable, Category = "Hack|Events")
	FCHHackScoreChanged OnScoreChanged;

	UPROPERTY(BlueprintAssignable, Category = "Hack|Events")
	FCHHackVisualsDropped OnVisualsDropped;

	UPROPERTY(BlueprintAssignable, Category = "Hack|Events")
	FCHHackRunFinished OnRunFinished;

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Hack")
	void StartRun();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Hack")
	void AbortRun();

	/** Throw a switch by id. Awards ScoreValue only when the throw is the correct one. */
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Hack")
	bool TryThrowSwitch(FName SwitchId);

	/** Register a hit or miss on a timed action prompt (reroute, pulse, dodge). */
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Hack")
	void RegisterActionPrompt(bool bHit, int32 Points = 8);

	/** Record a housing-form bit so the character seed can be generated later. */
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Hack")
	void SetFormChoiceBits(int32 Mask, int32 BitCount = 16);

	UFUNCTION(BlueprintPure, Category = "College Hacker|Hack")
	float GetRemainingSeconds() const { return RemainingSeconds; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|Hack")
	int32 GetScore() const { return Score; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|Hack")
	bool IsRunActive() const { return bRunActive; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|Hack")
	bool HaveVisualsDropped() const { return bVisualsDropped; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|Hack")
	ECHHackBonusTier ResolveBonusTier(int32 InScore) const;

	UFUNCTION(BlueprintPure, Category = "College Hacker|Hack")
	FCHMinigameResult GetResult() const { return LastResult; }

	/** Default board used if Switches is empty when StartRun is called. */
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Hack")
	void PopulateDefaultBoard();

protected:
	virtual void BeginPlay() override;

	void FinishRun(bool bTimedOut);
	void AddScore(int32 Delta);

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Hack|State")
	bool bRunActive = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Hack|State")
	bool bVisualsDropped = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Hack|State")
	float RemainingSeconds = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Hack|State")
	int32 Score = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Hack|State")
	int32 SwitchesCorrect = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Hack|State")
	int32 ActionPromptsHit = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Hack|State")
	int32 FormChoiceMask = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Hack|State")
	FCHMinigameResult LastResult;
};
