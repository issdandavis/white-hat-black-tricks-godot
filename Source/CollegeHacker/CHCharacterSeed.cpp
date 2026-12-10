#include "CHCharacterSeed.h"

FCHCharacterSeed UCHCharacterSeedGenerator::GenerateFromMinigame(const FCHMinigameResult& Result)
{
	FCHCharacterSeed Seed;

	const int32 Mask = Result.FormChoiceMask;
	const int32 AncestryIndex = FMath::Clamp(Mask & 0x07, 0, 5);
	const int32 BuildIndex = FMath::Clamp((Mask >> 3) & 0x03, 0, 2);
	const int32 HobbyIndex = FMath::Clamp((Mask >> 5) & 0x03, 0, 2);
	const int32 HeightOffset = FMath::Clamp((Mask >> 7) & 0xFF, 0, 55);

	Seed.Ancestry = static_cast<ECHAncestryPreset>(AncestryIndex);
	Seed.Build = static_cast<ECHBodyBuild>(BuildIndex);
	Seed.Hobby = static_cast<ECHHobby>(FMath::Min(HobbyIndex, 2));
	Seed.HeightCm = 150.0f + static_cast<float>(HeightOffset);

	// Mix in score so two identical form fills with different runs still match
	// on appearance (form bits dominate) but the hash stays unique per run.
	Seed.SourceHash = HashCombine(HashCombine(Mask, Result.Score), static_cast<int32>(Result.BonusTier));
	return Seed;
}

FText UCHCharacterSeedGenerator::GetHobbyTimeTable(const ECHHobby Hobby)
{
	switch (Hobby)
	{
	case ECHHobby::Darts:
		return NSLOCTEXT("CollegeHacker", "HobbyTimeDarts",
			"Short evening sessions at the union rec room. Fine aim, short bursts, a little social.");
	case ECHHobby::Chess:
		return NSLOCTEXT("CollegeHacker", "HobbyTimeChess",
			"Longer sit-down blocks during campus club hours. Pattern memory and planning.");
	case ECHHobby::VideoGames:
	default:
		return NSLOCTEXT("CollegeHacker", "HobbyTimeGames",
			"Flexible late-night sessions at a dorm or lab PC. Twitch timing and UI literacy.");
	}
}

FText UCHCharacterSeedGenerator::GetHobbyBonusDescription(const ECHHobby Hobby)
{
	switch (Hobby)
	{
	case ECHHobby::Darts:
		return NSLOCTEXT("CollegeHacker", "HobbyBonusDarts",
			"Slightly tighter throw and timing windows on switch-toss prompts.");
	case ECHHobby::Chess:
		return NSLOCTEXT("CollegeHacker", "HobbyBonusChess",
			"A short extra think window on puzzle beats, and one valid switch can highlight.");
	case ECHHobby::VideoGames:
	default:
		return NSLOCTEXT("CollegeHacker", "HobbyBonusGames",
			"Slightly snappier cyberspace flight handling and shorter tutorial prompts.");
	}
}

float UCHCharacterSeedGenerator::GetHobbyBonusScalar(const ECHHobby Hobby, const FName BonusId)
{
	// Keep these small. Habits bound skill; they do not replace it.
	if (BonusId == FName(TEXT("ThrowTiming")))
	{
		return (Hobby == ECHHobby::Darts) ? 1.08f : 1.0f;
	}
	if (BonusId == FName(TEXT("ThinkWindow")))
	{
		return (Hobby == ECHHobby::Chess) ? 1.15f : 1.0f;
	}
	if (BonusId == FName(TEXT("FlightHandling")) || BonusId == FName(TEXT("TutorialSkip")))
	{
		return (Hobby == ECHHobby::VideoGames) ? 1.08f : 1.0f;
	}
	return 1.0f;
}
