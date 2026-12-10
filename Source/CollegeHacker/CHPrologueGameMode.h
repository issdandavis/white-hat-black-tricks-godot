#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "CHTypes.h"
#include "CHCharacterSeed.h"
#include "CHPrologueGameMode.generated.h"

class ACHHackMinigameManager;
class UCHCyberspaceColorFillController;
class ACHProloguePlayerController;
class UCHQTESequenceComponent;
class ACHTourGuideNPC;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FCHPrologueBeatChanged, ECHPrologueBeat, NewBeat, ECHPrologueBeat, PreviousBeat);

/**
 * GameMode for the Harbor State College prologue: first-person car ride,
 * holographic phone hack, cyberspace flight, server minigame, arrival along
 * the same route, and the gym-basement dorm reveal.
 *
 * Create a Blueprint subclass (BP_PrologueGameMode) if you need to assign
 * default pawns, input-asset references on the player controller, or
 * level-sequence actors for the cutscenes listed under Chapters/01_Arrival/.
 */
UCLASS(Blueprintable)
class COLLEGEHACKER_API ACHPrologueGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	ACHPrologueGameMode();

	virtual void BeginPlay() override;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Prologue")
	ECHPrologueBeat CurrentBeat = ECHPrologueBeat::None;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Prologue")
	FCHCharacterSeed PlayerSeed;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Prologue")
	FCHMinigameResult HackResult;

	/** If true, BeginPlay starts the car-ride beat automatically. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Prologue")
	bool bAutoStartPrologue = true;

	UPROPERTY(BlueprintAssignable, Category = "Prologue|Events")
	FCHPrologueBeatChanged OnBeatChanged;

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void StartPrologue();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void AdvanceBeat(ECHPrologueBeat NewBeat);

	UFUNCTION(BlueprintPure, Category = "College Hacker|Prologue")
	ACHHackMinigameManager* GetHackManager() const { return HackManager; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|Prologue")
	ECHHackBonusTier GetGrantedBonus() const { return HackResult.BonusTier; }

	UFUNCTION(BlueprintPure, Category = "College Hacker|Prologue")
	bool DoesShowerWorkOnNightOne() const;

	UFUNCTION(BlueprintPure, Category = "College Hacker|Prologue")
	bool HasPlantedFacultyChiefCredentials() const;

	// Input notifications from ACHProloguePlayerController. Safe no-ops when
	// the current beat does not use that verb.

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void NotifyPhoneInteract();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void NotifyConfirm();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void NotifyCancel();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void NotifyHackPrimary();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void NotifyHackSecondary();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void NotifyHackBoost();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void NotifyToggleSunglasses();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void NotifyQTEButton(ECHQTEButton Button);

	UFUNCTION(BlueprintPure, Category = "College Hacker|Prologue")
	UCHQTESequenceComponent* GetQTE() const { return QTESequence; }

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Prologue")
	void StartHatChaseQTE();

protected:
	void ApplyInputContextForBeat(ECHPrologueBeat Beat);
	void HandleMinigameFinished(FCHMinigameResult Result);

	UFUNCTION()
	void OnMinigameFinished(FCHMinigameResult Result);

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Prologue")
	TObjectPtr<ACHHackMinigameManager> HackManager;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Prologue")
	TObjectPtr<UCHQTESequenceComponent> QTESequence;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Prologue")
	TObjectPtr<ACHTourGuideNPC> TourGuide;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Prologue")
	bool bSunglassesOn = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Prologue")
	bool bPhoneRaised = false;
};
