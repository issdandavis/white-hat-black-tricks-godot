#include "CHQTESequenceComponent.h"

UCHQTESequenceComponent::UCHQTESequenceComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
}

void UCHQTESequenceComponent::BeginPlay()
{
	Super::BeginPlay();
}

void UCHQTESequenceComponent::LoadHatChaseFenceSequence()
{
	Steps.Reset();

	auto AddStep = [this](const TCHAR* Id, const ECHQTEButton Button, const float Window, const float Perfect, const TCHAR* Label)
	{
		FCHQTEStep Step;
		Step.StepId = FName(Id);
		Step.Button = Button;
		Step.WindowSeconds = Window;
		Step.PerfectInnerSeconds = Perfect;
		Step.EarlyBufferSeconds = 0.08f;
		Step.PromptLabel = FText::FromString(Label);
		Steps.Add(Step);
	};

	// Windows match Chapters/01_Arrival/05_Cafe_and_Hat_Chase.md.
	AddStep(TEXT("ForwardJump"), ECHQTEButton::X, 0.50f, 0.26f, TEXT("JUMP"));
	AddStep(TEXT("FenceVault"),  ECHQTEButton::Y, 0.42f, 0.22f, TEXT("VAULT"));
	AddStep(TEXT("BoardKick"),   ECHQTEButton::B, 0.35f, 0.19f, TEXT("KICK"));
}

void UCHQTESequenceComponent::StartSequence()
{
	if (bSequenceActive)
	{
		return;
	}
	if (Steps.Num() == 0)
	{
		LoadHatChaseFenceSequence();
	}

	StepResults.Init(ECHQTEPromptResult::Pending, Steps.Num());
	HitCount = 0;
	CurrentStepIndex = 0;
	ElapsedInStep = 0.0f;
	GapRemaining = 0.0f;
	BufferedButton.Reset();
	bSequenceActive = true;
	SetComponentTickEnabled(true);
	OpenCurrentStep();
}

void UCHQTESequenceComponent::CancelSequence()
{
	if (!bSequenceActive)
	{
		return;
	}
	bSequenceActive = false;
	SetComponentTickEnabled(false);
	BufferedButton.Reset();
	OnSequenceFinished.Broadcast(HitCount, Steps.Num());
}

bool UCHQTESequenceComponent::WasFullSuccess() const
{
	if (StepResults.Num() == 0 || StepResults.Num() != Steps.Num())
	{
		return false;
	}
	for (const ECHQTEPromptResult Result : StepResults)
	{
		if (Result != ECHQTEPromptResult::Perfect && Result != ECHQTEPromptResult::Good)
		{
			return false;
		}
	}
	return true;
}

void UCHQTESequenceComponent::OpenCurrentStep()
{
	if (!Steps.IsValidIndex(CurrentStepIndex))
	{
		return;
	}
	ElapsedInStep = 0.0f;
	OnPromptStarted.Broadcast(CurrentStepIndex, Steps[CurrentStepIndex]);

	if (BufferedButton.IsSet())
	{
		const ECHQTEButton Held = BufferedButton.GetValue();
		BufferedButton.Reset();
		NotifyButton(Held);
	}
}

void UCHQTESequenceComponent::NotifyButton(const ECHQTEButton Button)
{
	if (!bSequenceActive || !Steps.IsValidIndex(CurrentStepIndex))
	{
		return;
	}
	if (GapRemaining > 0.0f)
	{
		const FCHQTEStep& Upcoming = Steps[CurrentStepIndex];
		if (GapRemaining <= Upcoming.EarlyBufferSeconds)
		{
			BufferedButton = Button;
		}
		return;
	}

	const FCHQTEStep& Step = Steps[CurrentStepIndex];

	if (Button != Step.Button)
	{
		ResolveCurrentStep(ECHQTEPromptResult::WrongButton, Button);
		return;
	}

	const float HalfPerfect = Step.PerfectInnerSeconds * 0.5f;
	const float WindowCenter = Step.WindowSeconds * 0.5f;
	const float DistFromCenter = FMath::Abs(ElapsedInStep - WindowCenter);
	if (DistFromCenter <= HalfPerfect)
	{
		ResolveCurrentStep(ECHQTEPromptResult::Perfect, Button);
	}
	else if (ElapsedInStep <= Step.WindowSeconds)
	{
		ResolveCurrentStep(ECHQTEPromptResult::Good, Button);
	}
}

void UCHQTESequenceComponent::TickComponent(const float DeltaTime, const ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (!bSequenceActive)
	{
		return;
	}

	if (GapRemaining > 0.0f)
	{
		GapRemaining = FMath::Max(0.0f, GapRemaining - DeltaTime);
		if (GapRemaining <= 0.0f)
		{
			OpenCurrentStep();
		}
		return;
	}

	if (!Steps.IsValidIndex(CurrentStepIndex))
	{
		return;
	}

	ElapsedInStep += DeltaTime;
	const FCHQTEStep& Step = Steps[CurrentStepIndex];
	if (ElapsedInStep > Step.WindowSeconds)
	{
		ResolveCurrentStep(ECHQTEPromptResult::Missed, Step.Button);
	}
}

void UCHQTESequenceComponent::ResolveCurrentStep(const ECHQTEPromptResult Result, const ECHQTEButton Pressed)
{
	if (!Steps.IsValidIndex(CurrentStepIndex))
	{
		return;
	}

	StepResults[CurrentStepIndex] = Result;
	if (Result == ECHQTEPromptResult::Perfect || Result == ECHQTEPromptResult::Good)
	{
		++HitCount;
	}

	OnPromptResolved.Broadcast(CurrentStepIndex, Result, Pressed);
	AdvanceOrFinish();
}

void UCHQTESequenceComponent::AdvanceOrFinish()
{
	++CurrentStepIndex;
	BufferedButton.Reset();

	if (!Steps.IsValidIndex(CurrentStepIndex))
	{
		bSequenceActive = false;
		SetComponentTickEnabled(false);
		OnSequenceFinished.Broadcast(HitCount, Steps.Num());
		return;
	}

	// Misses on earlier steps tighten later windows slightly, matching the spec.
	if (CurrentStepIndex < Steps.Num())
	{
		if (StepResults.IsValidIndex(0) && StepResults[0] == ECHQTEPromptResult::Missed && CurrentStepIndex == 1)
		{
			Steps[1].WindowSeconds = FMath::Max(0.20f, Steps[1].WindowSeconds - 0.08f);
		}
		if (StepResults.IsValidIndex(1) && (StepResults[1] == ECHQTEPromptResult::Missed || StepResults[1] == ECHQTEPromptResult::WrongButton) && CurrentStepIndex == 2)
		{
			Steps[2].WindowSeconds = FMath::Max(0.18f, Steps[2].WindowSeconds - 0.06f);
		}
	}

	GapRemaining = GapBetweenSteps;
	ElapsedInStep = 0.0f;
}
