#include "CHHackMinigameManager.h"

ACHHackMinigameManager::ACHHackMinigameManager()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
}

void ACHHackMinigameManager::BeginPlay()
{
	Super::BeginPlay();
}

void ACHHackMinigameManager::Tick(const float DeltaTime)
{
	Super::Tick(DeltaTime);

	if (!bRunActive)
	{
		return;
	}

	RemainingSeconds = FMath::Max(0.0f, RemainingSeconds - DeltaTime);

	if (!bVisualsDropped && RemainingSeconds <= VisualsDropAtSeconds)
	{
		bVisualsDropped = true;
		OnVisualsDropped.Broadcast();
	}

	if (RemainingSeconds <= 0.0f)
	{
		FinishRun(true);
	}
}

void ACHHackMinigameManager::PopulateDefaultBoard()
{
	Switches.Reset();

	auto AddSwitch = [this](const TCHAR* Id, const bool bCorrect, const int32 Value)
	{
		FCHSwitchState State;
		State.SwitchId = FName(Id);
		State.bIsThrown = false;
		State.bIsCorrect = bCorrect;
		State.ScoreValue = Value;
		Switches.Add(State);
	};

	// A short, action-paced board: some are decoys, some must be thrown.
	AddSwitch(TEXT("RackA_Port3"), true, 12);
	AddSwitch(TEXT("RackA_Port7"), false, 0);
	AddSwitch(TEXT("RackB_BusLatch"), true, 14);
	AddSwitch(TEXT("RackB_Failover"), false, 0);
	AddSwitch(TEXT("HousingQueue_Priority"), true, 16);
	AddSwitch(TEXT("HousingQueue_Overflow"), true, 10);
	AddSwitch(TEXT("FratBasement_Unlisted"), true, 18);	// C05: was GymBasement_Unlisted
	AddSwitch(TEXT("CSSID_Letterhead"), true, 12);
	AddSwitch(TEXT("Audit_Tripwire"), false, 0);
}

void ACHHackMinigameManager::StartRun()
{
	if (bRunActive)
	{
		return;
	}

	if (Switches.Num() == 0)
	{
		PopulateDefaultBoard();
	}

	for (FCHSwitchState& Switch : Switches)
	{
		Switch.bIsThrown = false;
	}

	Score = 0;
	SwitchesCorrect = 0;
	ActionPromptsHit = 0;
	// FormChoiceMask is left intact so in-run housing-form picks survive a restart
	// only if the designer clears it first. A fresh prologue start zeroes it.
	bVisualsDropped = false;
	RemainingSeconds = TimeLimitSeconds;
	bRunActive = true;
	LastResult = FCHMinigameResult();
	SetActorTickEnabled(true);
	OnScoreChanged.Broadcast(Score);
}

void ACHHackMinigameManager::AbortRun()
{
	if (bRunActive)
	{
		FinishRun(false);
	}
}

bool ACHHackMinigameManager::TryThrowSwitch(const FName SwitchId)
{
	if (!bRunActive)
	{
		return false;
	}

	for (FCHSwitchState& Switch : Switches)
	{
		if (Switch.SwitchId != SwitchId)
		{
			continue;
		}

		if (Switch.bIsThrown)
		{
			return false;
		}

		Switch.bIsThrown = true;
		if (Switch.bIsCorrect)
		{
			++SwitchesCorrect;
			AddScore(Switch.ScoreValue);
		}
		else
		{
			// A wrong throw costs a little time and a little score, never the run.
			AddScore(-4);
			RemainingSeconds = FMath::Max(0.0f, RemainingSeconds - 2.0f);
		}
		return Switch.bIsCorrect;
	}

	return false;
}

void ACHHackMinigameManager::RegisterActionPrompt(const bool bHit, const int32 Points)
{
	if (!bRunActive)
	{
		return;
	}

	if (bHit)
	{
		++ActionPromptsHit;
		AddScore(FMath::Max(0, Points));
	}
	else
	{
		AddScore(-2);
	}
}

void ACHHackMinigameManager::SetFormChoiceBits(const int32 Mask, const int32 BitCount)
{
	const int32 ClampedBits = FMath::Clamp(BitCount, 1, 31);
	const int32 BitMask = (ClampedBits >= 31) ? 0x7fffffff : ((1 << ClampedBits) - 1);
	FormChoiceMask = Mask & BitMask;
}

ECHHackBonusTier ACHHackMinigameManager::ResolveBonusTier(const int32 InScore) const
{
	if (InScore >= PetGeckoScore)
	{
		return ECHHackBonusTier::PetGecko;
	}
	if (InScore >= GeckoEggScore)
	{
		return ECHHackBonusTier::GeckoEgg;
	}
	if (InScore >= MagazineScore)
	{
		return ECHHackBonusTier::Magazine;
	}
	if (InScore >= ShowerScore)
	{
		return ECHHackBonusTier::ShowerNightOne;
	}
	return ECHHackBonusTier::None;
}

void ACHHackMinigameManager::AddScore(const int32 Delta)
{
	const int32 NewScore = FMath::Clamp(Score + Delta, 0, MaxScore);
	if (NewScore != Score)
	{
		Score = NewScore;
		OnScoreChanged.Broadcast(Score);
	}
}

void ACHHackMinigameManager::FinishRun(const bool bTimedOut)
{
	bRunActive = false;
	SetActorTickEnabled(false);

	LastResult.Score = Score;
	LastResult.MaxScore = MaxScore;
	LastResult.BonusTier = ResolveBonusTier(Score);
	LastResult.bTimedOut = bTimedOut;
	LastResult.bVisualsDropped = bVisualsDropped;
	LastResult.SwitchesCorrect = SwitchesCorrect;
	LastResult.ActionPromptsHit = ActionPromptsHit;
	LastResult.FormChoiceMask = FormChoiceMask;
	// Story flag, not a skill check. The reveal in Section 11 always has a plant.
	LastResult.bPlantedFacultyChiefCredentials = true;

	OnRunFinished.Broadcast(LastResult);
}
