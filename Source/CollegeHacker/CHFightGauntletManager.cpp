#include "CHFightGauntletManager.h"

ACHFightGauntletManager::ACHFightGauntletManager()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
}

void ACHFightGauntletManager::BeginPlay()
{
	Super::BeginPlay();
}

void ACHFightGauntletManager::LoadDefaultChapterOneWaves()
{
	Waves.Reset();

	auto AddWave = [this](const TCHAR* Id, const int32 Count, const bool bLoss, const float LossAfter)
	{
		FCHGauntletWave Wave;
		Wave.WaveId = FName(Id);
		Wave.EnemyCount = Count;
		Wave.bIsScriptedLoss = bLoss;
		Wave.ScriptedLossAfterSeconds = LossAfter;
		Waves.Add(Wave);
	};

	// Matches Chapters/01_Arrival/10_Fight_Club.md.
	AddWave(TEXT("Rookies"), 2, false, 0.0f);
	AddWave(TEXT("Mixed"), 2, false, 0.0f);
	AddWave(TEXT("Crowd"), 3, false, 0.0f);
	AddWave(TEXT("Amari"), 1, true, 10.0f);
}

void ACHFightGauntletManager::StartGauntlet()
{
	if (Phase != ECHGauntletPhase::Idle && Phase != ECHGauntletPhase::Finished)
	{
		return;
	}
	if (Waves.Num() == 0)
	{
		LoadDefaultChapterOneWaves();
	}

	bScriptedLossLocked = false;
	CurrentWaveIndex = 0;
	GapRemaining = 0.0f;
	SetActorTickEnabled(true);
	BeginCurrentWave();
}

void ACHFightGauntletManager::AbortGauntlet()
{
	Phase = ECHGauntletPhase::Idle;
	SetActorTickEnabled(false);
	bScriptedLossLocked = false;
}

void ACHFightGauntletManager::RetryCurrentWave()
{
	if (!Waves.IsValidIndex(CurrentWaveIndex))
	{
		return;
	}
	if (Waves[CurrentWaveIndex].bIsScriptedLoss || bScriptedLossLocked)
	{
		return;
	}
	BeginCurrentWave();
}

void ACHFightGauntletManager::BeginCurrentWave()
{
	if (!Waves.IsValidIndex(CurrentWaveIndex))
	{
		Phase = ECHGauntletPhase::Finished;
		SetActorTickEnabled(false);
		OnGauntletFinished.Broadcast();
		return;
	}

	const FCHGauntletWave& Wave = Waves[CurrentWaveIndex];
	EnemiesRemaining = Wave.EnemyCount;
	WaveElapsed = 0.0f;
	Phase = Wave.bIsScriptedLoss ? ECHGauntletPhase::FinalScriptedLoss : ECHGauntletPhase::Wave;
	OnWaveStarted.Broadcast(CurrentWaveIndex);
}

void ACHFightGauntletManager::NotifyEnemyDown()
{
	if (Phase != ECHGauntletPhase::Wave)
	{
		return;
	}
	EnemiesRemaining = FMath::Max(0, EnemiesRemaining - 1);
	if (EnemiesRemaining <= 0)
	{
		HandleWaveCleared();
	}
}

void ACHFightGauntletManager::HandleWaveCleared()
{
	Phase = ECHGauntletPhase::WaveClear;
	OnWaveCleared.Broadcast(CurrentWaveIndex);
	++CurrentWaveIndex;
	if (!Waves.IsValidIndex(CurrentWaveIndex))
	{
		Phase = ECHGauntletPhase::Finished;
		SetActorTickEnabled(false);
		OnGauntletFinished.Broadcast();
		return;
	}
	GapRemaining = SecondsBetweenWaves;
}

void ACHFightGauntletManager::BeginScriptedLoss()
{
	if (bScriptedLossLocked)
	{
		return;
	}
	bScriptedLossLocked = true;
	Phase = ECHGauntletPhase::FinalScriptedLoss;
	OnScriptedLoss.Broadcast();
	Phase = ECHGauntletPhase::Finished;
	SetActorTickEnabled(false);
	OnGauntletFinished.Broadcast();
}

void ACHFightGauntletManager::Tick(const float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (GapRemaining > 0.0f)
	{
		GapRemaining = FMath::Max(0.0f, GapRemaining - DeltaTime);
		if (GapRemaining <= 0.0f)
		{
			BeginCurrentWave();
		}
		return;
	}

	if (!Waves.IsValidIndex(CurrentWaveIndex))
	{
		return;
	}

	const FCHGauntletWave& Wave = Waves[CurrentWaveIndex];
	if (Phase == ECHGauntletPhase::FinalScriptedLoss && Wave.bIsScriptedLoss && !bScriptedLossLocked)
	{
		WaveElapsed += DeltaTime;
		if (WaveElapsed >= Wave.ScriptedLossAfterSeconds)
		{
			BeginScriptedLoss();
		}
	}
}
