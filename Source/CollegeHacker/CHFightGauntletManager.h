#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CHTypes.h"
#include "CHFightGauntletManager.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FCHGauntletWaveStarted, int32, WaveIndex);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FCHGauntletWaveCleared, int32, WaveIndex);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FCHGauntletScriptedLoss);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FCHGauntletFinished);

/**
 * Chapter 1 fight-club gauntlet. Waves 1-3 are fair and winnable (and can
 * be retried). The final wave is a scripted loss: Amari (or the authored
 * final opponent) always puts Jules down after a short exchange. There is
 * no hidden win path.
 *
 * Place one in the basement main hall. Spawned enemy actors are the
 * designer's job; this actor only owns phase, timing, and the inevitable
 * knockdown.
 */
UCLASS(Blueprintable)
class COLLEGEHACKER_API ACHFightGauntletManager : public AActor
{
	GENERATED_BODY()

public:
	ACHFightGauntletManager();

	virtual void Tick(float DeltaTime) override;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gauntlet")
	TArray<FCHGauntletWave> Waves;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gauntlet", meta = (ClampMin = "0.0"))
	float SecondsBetweenWaves = 2.0f;

	UPROPERTY(BlueprintAssignable, Category = "Gauntlet|Events")
	FCHGauntletWaveStarted OnWaveStarted;

	UPROPERTY(BlueprintAssignable, Category = "Gauntlet|Events")
	FCHGauntletWaveCleared OnWaveCleared;

	UPROPERTY(BlueprintAssignable, Category = "Gauntlet|Events")
	FCHGauntletScriptedLoss OnScriptedLoss;

	UPROPERTY(BlueprintAssignable, Category = "Gauntlet|Events")
	FCHGauntletFinished OnGauntletFinished;

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Gauntlet")
	void LoadDefaultChapterOneWaves();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Gauntlet")
	void StartGauntlet();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Gauntlet")
	void AbortGauntlet();

	/** Call when one spawned enemy in the current (non-scripted) wave is down. */
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Gauntlet")
	void NotifyEnemyDown();

	/** Retry the current fair wave after a player knockdown. No-ops on the final wave. */
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Gauntlet")
	void RetryCurrentWave();

	UFUNCTION(BlueprintPure, Category = "College Hacker|Gauntlet")
	ECHGauntletPhase GetPhase() const { return Phase; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|Gauntlet")
	int32 GetCurrentWaveIndex() const { return CurrentWaveIndex; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|Gauntlet")
	bool IsScriptedLossLocked() const { return bScriptedLossLocked; }

protected:
	virtual void BeginPlay() override;

	void BeginCurrentWave();
	void HandleWaveCleared();
	void BeginScriptedLoss();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gauntlet|State")
	ECHGauntletPhase Phase = ECHGauntletPhase::Idle;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gauntlet|State")
	int32 CurrentWaveIndex = INDEX_NONE;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gauntlet|State")
	int32 EnemiesRemaining = 0;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gauntlet|State")
	float WaveElapsed = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gauntlet|State")
	float GapRemaining = 0.0f;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gauntlet|State")
	bool bScriptedLossLocked = false;
};
