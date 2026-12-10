#pragma once

#include "CoreMinimal.h"
#include "CHTypes.generated.h"

/**
 * Ordered beats of Chapter 1 (Arrival), from the first-person car ride
 * through the cafe, hat chase, coal-chute entry, fight-club gauntlet, and chief reveal.
 */
UENUM(BlueprintType)
enum class ECHPrologueBeat : uint8
{
	None				UMETA(DisplayName = "None"),
	CarRide				UMETA(DisplayName = "Car Ride"),
	PhoneHack			UMETA(DisplayName = "Phone Hack"),
	CyberspaceFlight	UMETA(DisplayName = "Cyberspace Flight"),
	RouterJump			UMETA(DisplayName = "Router Jump"),
	ServerMinigame		UMETA(DisplayName = "Server Minigame"),
	ArrivalPullIn		UMETA(DisplayName = "Arrival Pull-In"),
	ArrivalCinematic	UMETA(DisplayName = "Arrival Cinematic"),
	DumpReveal			UMETA(DisplayName = "Dump Reveal"),
	FratHook			UMETA(DisplayName = "Start-a-Frat Hook"),
	Cleanup				UMETA(DisplayName = "Cleanup Tasks"),
	CafeVisit			UMETA(DisplayName = "Cafe Visit"),
	CampusTraversal		UMETA(DisplayName = "Campus Traversal"),
	HatChase			UMETA(DisplayName = "Hat Chase"),
	HatChaseQTE			UMETA(DisplayName = "Hat Chase QTE"),
	TourGuideRecruit	UMETA(DisplayName = "Tour Guide Recruit"),
	CampusTour			UMETA(DisplayName = "Campus Tour"),
	RoofSneakIn			UMETA(DisplayName = "Roof Sneak-In"),
	SideYardBrawl		UMETA(DisplayName = "Side-Yard Brawl"),	// C05: was RoofBrawl (coal chute side yard, frat house)
	FightClubWatch		UMETA(DisplayName = "Fight Club Watch"),
	FightGauntlet		UMETA(DisplayName = "Fight Gauntlet"),
	ScriptedLoss		UMETA(DisplayName = "Scripted Loss"),
	CharterArrival		UMETA(DisplayName = "Charter Arrival"),
	ChiefReveal			UMETA(DisplayName = "Chief Reveal"),
	Complete			UMETA(DisplayName = "Chapter 1 Complete")
};

/**
 * Bonus granted when the housing-server minigame timer expires, based on score.
 * The room assignment itself always succeeds; only the extras change.
 *
 *  None            — shower stays off on night 1, no lockbox extras
 *  ShowerNightOne  — "wait, why's the water off, let me just..." then shower works
 *  Magazine        — shower night 1, plus a lockbox with a magazine
 *  GeckoEgg        — shower night 1, plus a lockbox with a gecko egg (hatch later)
 *  PetGecko        — shower night 1, plus a pet gecko already in the room
 */
UENUM(BlueprintType)
enum class ECHHackBonusTier : uint8
{
	None			UMETA(DisplayName = "No Bonus"),
	ShowerNightOne	UMETA(DisplayName = "Shower Works Night One"),
	Magazine		UMETA(DisplayName = "Lockbox Magazine"),
	GeckoEgg		UMETA(DisplayName = "Gecko Egg"),
	PetGecko		UMETA(DisplayName = "Pet Gecko")
};

/** Visual ancestry preset used only to seed the arrival-cutscene face. */
UENUM(BlueprintType)
enum class ECHAncestryPreset : uint8
{
	PresetA		UMETA(DisplayName = "Preset A"),
	PresetB		UMETA(DisplayName = "Preset B"),
	PresetC		UMETA(DisplayName = "Preset C"),
	PresetD		UMETA(DisplayName = "Preset D"),
	PresetE		UMETA(DisplayName = "Preset E"),
	PresetF		UMETA(DisplayName = "Preset F")
};

UENUM(BlueprintType)
enum class ECHBodyBuild : uint8
{
	Slim		UMETA(DisplayName = "Slim"),
	Average		UMETA(DisplayName = "Average"),
	Heavy		UMETA(DisplayName = "Heavy")
};

/**
 * One hobby picked (or implied) during the minigame housing form.
 * Each hobby uses a different time table on campus and a small, bounded bonus.
 */
UENUM(BlueprintType)
enum class ECHHobby : uint8
{
	Darts		UMETA(DisplayName = "Darts"),
	Chess		UMETA(DisplayName = "Chess"),
	VideoGames	UMETA(DisplayName = "Video Games")
};

/** One switch in the server minigame: a facing, a latch, or a timed gate. */
USTRUCT(BlueprintType)
struct COLLEGEHACKER_API FCHSwitchState
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	FName SwitchId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	bool bIsThrown = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	bool bIsCorrect = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	int32 ScoreValue = 10;
};

/** Snapshot of a finished (or timed-out) housing-server run. */
USTRUCT(BlueprintType)
struct COLLEGEHACKER_API FCHMinigameResult
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	int32 Score = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	int32 MaxScore = 100;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	ECHHackBonusTier BonusTier = ECHHackBonusTier::None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	bool bTimedOut = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	bool bVisualsDropped = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	int32 SwitchesCorrect = 0;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	int32 ActionPromptsHit = 0;

	/** Bits set by the housing-form panels the player filled mid-run. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	int32 FormChoiceMask = 0;

	/**
	 * Story flag: Jules planted a fictional faculty-chief / CSSID identity
	 * on HarborNet. Always true when a run finishes or times out. This is
	 * not a real credential and has no real-world method attached.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Hack")
	bool bPlantedFacultyChiefCredentials = false;
};

/** Face-button prompt used by the hat-chase fence QTE (Xbox X / Y / B). */
UENUM(BlueprintType)
enum class ECHQTEButton : uint8
{
	X	UMETA(DisplayName = "X (Jump)"),
	Y	UMETA(DisplayName = "Y (Vault)"),
	B	UMETA(DisplayName = "B (Board Kick)")
};

UENUM(BlueprintType)
enum class ECHQTEPromptResult : uint8
{
	Pending			UMETA(DisplayName = "Pending"),
	Perfect			UMETA(DisplayName = "Perfect"),
	Good			UMETA(DisplayName = "Good"),
	Missed			UMETA(DisplayName = "Missed"),
	WrongButton		UMETA(DisplayName = "Wrong Button")
};

/** One timed prompt inside a QTE sequence. Windows are in seconds. */
USTRUCT(BlueprintType)
struct COLLEGEHACKER_API FCHQTEStep
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "QTE")
	FName StepId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "QTE")
	ECHQTEButton Button = ECHQTEButton::X;

	/** Total time the prompt is on screen and can still be hit. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "QTE", meta = (ClampMin = "0.05"))
	float WindowSeconds = 0.45f;

	/** Inner window, centered in WindowSeconds, that scores Perfect. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "QTE", meta = (ClampMin = "0.05"))
	float PerfectInnerSeconds = 0.22f;

	/** Input buffered this long before the window opens still counts as Good. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "QTE", meta = (ClampMin = "0.0"))
	float EarlyBufferSeconds = 0.08f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "QTE")
	FText PromptLabel;
};

UENUM(BlueprintType)
enum class ECHRecruitState : uint8
{
	Stranger		UMETA(DisplayName = "Stranger"),
	MetAfterChase	UMETA(DisplayName = "Met After Chase"),
	Recruited		UMETA(DisplayName = "Recruited"),
	Touring			UMETA(DisplayName = "Giving a Tour"),
	Dismissed		UMETA(DisplayName = "Dismissed")
};

UENUM(BlueprintType)
enum class ECHGauntletPhase : uint8
{
	Idle				UMETA(DisplayName = "Idle"),
	Wave				UMETA(DisplayName = "Wave"),
	WaveClear			UMETA(DisplayName = "Wave Clear"),
	FinalScriptedLoss	UMETA(DisplayName = "Final Scripted Loss"),
	Finished			UMETA(DisplayName = "Finished")
};

/** One wave of the Chapter 1 fight-club gauntlet. */
USTRUCT(BlueprintType)
struct COLLEGEHACKER_API FCHGauntletWave
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gauntlet")
	FName WaveId = NAME_None;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gauntlet", meta = (ClampMin = "1"))
	int32 EnemyCount = 2;

	/** If true, this wave cannot be won; the manager forces a knockdown. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gauntlet")
	bool bIsScriptedLoss = false;

	/** Seconds of fair input on a scripted-loss wave before the knockdown. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gauntlet", meta = (ClampMin = "0.0"))
	float ScriptedLossAfterSeconds = 10.0f;
};
