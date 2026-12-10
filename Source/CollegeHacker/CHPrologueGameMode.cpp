#include "CHPrologueGameMode.h"
#include "CHHackMinigameManager.h"
#include "CHProloguePlayerController.h"
#include "CHCharacterSeed.h"
#include "CHQTESequenceComponent.h"
#include "CHTourGuideNPC.h"
#include "GameFramework/DefaultPawn.h"
#include "InputMappingContext.h"

ACHPrologueGameMode::ACHPrologueGameMode()
{
	PlayerControllerClass = ACHProloguePlayerController::StaticClass();
	DefaultPawnClass = ADefaultPawn::StaticClass();
	// Swap DefaultPawnClass for a cyberspace pawn and an on-foot pawn in
	// BP_PrologueGameMode once those Blueprints exist.
	QTESequence = CreateDefaultSubobject<UCHQTESequenceComponent>(TEXT("QTESequence"));
}

void ACHPrologueGameMode::BeginPlay()
{
	Super::BeginPlay();

	FActorSpawnParameters Params;
	Params.Name = TEXT("HackMinigameManager");
	Params.Owner = this;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	HackManager = GetWorld()->SpawnActor<ACHHackMinigameManager>(ACHHackMinigameManager::StaticClass(), Params);
	if (HackManager)
	{
		HackManager->OnRunFinished.AddDynamic(this, &ACHPrologueGameMode::OnMinigameFinished);
	}

	if (bAutoStartPrologue)
	{
		StartPrologue();
	}
}

void ACHPrologueGameMode::StartPrologue()
{
	PlayerSeed = FCHCharacterSeed();
	HackResult = FCHMinigameResult();
	bSunglassesOn = false;
	bPhoneRaised = false;
	AdvanceBeat(ECHPrologueBeat::CarRide);
}

void ACHPrologueGameMode::AdvanceBeat(const ECHPrologueBeat NewBeat)
{
	const ECHPrologueBeat Previous = CurrentBeat;
	CurrentBeat = NewBeat;
	ApplyInputContextForBeat(NewBeat);

	if (HackManager && NewBeat == ECHPrologueBeat::ServerMinigame)
	{
		HackManager->StartRun();
	}

	OnBeatChanged.Broadcast(NewBeat, Previous);
}

void ACHPrologueGameMode::ApplyInputContextForBeat(const ECHPrologueBeat Beat)
{
	ACHProloguePlayerController* PC = Cast<ACHProloguePlayerController>(GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr);
	if (PC == nullptr)
	{
		return;
	}

	PC->ClearAllContexts();

	UInputMappingContext* Context = nullptr;
	switch (Beat)
	{
	case ECHPrologueBeat::CarRide:
		Context = PC->CarRideContext;
		break;
	case ECHPrologueBeat::PhoneHack:
		Context = PC->PhoneHackContext;
		break;
	case ECHPrologueBeat::CyberspaceFlight:
	case ECHPrologueBeat::RouterJump:
		Context = PC->CyberspaceContext;
		break;
	case ECHPrologueBeat::ServerMinigame:
		Context = PC->ServerMinigameContext;
		break;
	case ECHPrologueBeat::ArrivalPullIn:
	case ECHPrologueBeat::ArrivalCinematic:
	case ECHPrologueBeat::DumpReveal:
	case ECHPrologueBeat::FratHook:
	case ECHPrologueBeat::Cleanup:
	case ECHPrologueBeat::CafeVisit:
	case ECHPrologueBeat::CampusTraversal:
	case ECHPrologueBeat::HatChase:
	case ECHPrologueBeat::TourGuideRecruit:
	case ECHPrologueBeat::CampusTour:
	case ECHPrologueBeat::RoofSneakIn:
	case ECHPrologueBeat::SideYardBrawl:
	case ECHPrologueBeat::FightClubWatch:
	case ECHPrologueBeat::FightGauntlet:
	case ECHPrologueBeat::ScriptedLoss:
	case ECHPrologueBeat::CharterArrival:
	case ECHPrologueBeat::ChiefReveal:
	case ECHPrologueBeat::Complete:
		Context = PC->OnFootContext;
		break;
	case ECHPrologueBeat::HatChaseQTE:
		Context = PC->QTEContext;
		break;
	default:
		break;
	}

	if (Context)
	{
		PC->ActivateContext(Context, 0);
	}
}

void ACHPrologueGameMode::OnMinigameFinished(const FCHMinigameResult Result)
{
	HandleMinigameFinished(Result);
}

void ACHPrologueGameMode::HandleMinigameFinished(const FCHMinigameResult Result)
{
	HackResult = Result;
	PlayerSeed = UCHCharacterSeedGenerator::GenerateFromMinigame(Result);
	// Always continue. The room is already assigned; only the bonus tier changes.
	AdvanceBeat(ECHPrologueBeat::ArrivalPullIn);
}

bool ACHPrologueGameMode::DoesShowerWorkOnNightOne() const
{
	return HackResult.BonusTier != ECHHackBonusTier::None;
}

bool ACHPrologueGameMode::HasPlantedFacultyChiefCredentials() const
{
	return HackResult.bPlantedFacultyChiefCredentials;
}

void ACHPrologueGameMode::NotifyPhoneInteract()
{
	if (CurrentBeat == ECHPrologueBeat::CarRide && !bPhoneRaised)
	{
		bPhoneRaised = true;
		AdvanceBeat(ECHPrologueBeat::PhoneHack);
	}
}

void ACHPrologueGameMode::NotifyToggleSunglasses()
{
	bSunglassesOn = !bSunglassesOn;
	if (bSunglassesOn && bPhoneRaised && CurrentBeat == ECHPrologueBeat::PhoneHack)
	{
		AdvanceBeat(ECHPrologueBeat::CyberspaceFlight);
	}
}

void ACHPrologueGameMode::NotifyConfirm()
{
	if (CurrentBeat == ECHPrologueBeat::PhoneHack && bSunglassesOn)
	{
		AdvanceBeat(ECHPrologueBeat::CyberspaceFlight);
	}
}

void ACHPrologueGameMode::NotifyCancel()
{
	// Reserved for backing out of a holographic panel. The prologue itself
	// is on rails and cannot be cancelled from the car ride.
}

void ACHPrologueGameMode::NotifyHackPrimary()
{
	if (CurrentBeat == ECHPrologueBeat::ServerMinigame && HackManager)
	{
		// Blueprint or the minigame widget should call TryThrowSwitch with the
		// focused switch id. This C++ hook stays as a generic "confirm prompt."
		HackManager->RegisterActionPrompt(true, 8);
	}
}

void ACHPrologueGameMode::NotifyHackSecondary()
{
	if (CurrentBeat == ECHPrologueBeat::ServerMinigame && HackManager)
	{
		HackManager->RegisterActionPrompt(true, 5);
	}
}

void ACHPrologueGameMode::NotifyHackBoost()
{
	// Cyberspace dash is handled on the pawn. This hook exists so Blueprint
	// can bind a boost VFX or stamina cost without a second input path.
}

void ACHPrologueGameMode::NotifyQTEButton(const ECHQTEButton Button)
{
	if (QTESequence && QTESequence->IsSequenceActive())
	{
		QTESequence->NotifyButton(Button);
	}
}

void ACHPrologueGameMode::StartHatChaseQTE()
{
	if (QTESequence == nullptr)
	{
		return;
	}
	QTESequence->LoadHatChaseFenceSequence();
	AdvanceBeat(ECHPrologueBeat::HatChaseQTE);
	QTESequence->StartSequence();
}

