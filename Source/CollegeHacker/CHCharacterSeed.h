#pragma once

#include "CoreMinimal.h"
#include "CHTypes.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "CHCharacterSeed.generated.h"

/**
 * Deterministic appearance and habit seed for Jules, filled from choices
 * made on the holographic housing form during the server minigame.
 * The arrival cutscene is the first time we see the resulting face.
 */
USTRUCT(BlueprintType)
struct COLLEGEHACKER_API FCHCharacterSeed
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Character")
	ECHAncestryPreset Ancestry = ECHAncestryPreset::PresetA;

	/** Standing height in centimeters. Clamped to [150, 205] by the generator. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Character", meta = (ClampMin = "150", ClampMax = "205"))
	float HeightCm = 175.0f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Character")
	ECHBodyBuild Build = ECHBodyBuild::Average;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Character")
	ECHHobby Hobby = ECHHobby::VideoGames;

	/** Stable hash of the minigame form choices. Same inputs, same face. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Character")
	int32 SourceHash = 0;

	/** Uniform pawn scale implied by HeightCm, relative to a 175 cm authoring height. */
	float GetMeshScale() const { return HeightCm / 175.0f; }
};

/**
 * Builds an FCHCharacterSeed from a finished minigame result.
 * Form bits are packed in FormChoiceMask:
 *   bits 0-2  ancestry preset (0..5)
 *   bits 3-4  build (0 slim, 1 average, 2 heavy)
 *   bits 5-6  hobby (0 darts, 1 chess, 2 video games)
 *   bits 7-14 height offset from 150 cm (0..55, then +150)
 */
UCLASS()
class COLLEGEHACKER_API UCHCharacterSeedGenerator : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Character")
	static FCHCharacterSeed GenerateFromMinigame(const FCHMinigameResult& Result);

	UFUNCTION(BlueprintPure, Category = "College Hacker|Character")
	static FText GetHobbyTimeTable(ECHHobby Hobby);

	UFUNCTION(BlueprintPure, Category = "College Hacker|Character")
	static FText GetHobbyBonusDescription(ECHHobby Hobby);

	/** Bounded gameplay bonus used by the minigame and later systems. */
	UFUNCTION(BlueprintPure, Category = "College Hacker|Character")
	static float GetHobbyBonusScalar(ECHHobby Hobby, FName BonusId);
};
