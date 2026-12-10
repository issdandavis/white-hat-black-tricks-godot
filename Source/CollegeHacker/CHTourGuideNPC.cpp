#include "CHTourGuideNPC.h"

ACHTourGuideNPC::ACHTourGuideNPC()
{
	PrimaryActorTick.bCanEverTick = false;
	DisplayName = NSLOCTEXT("CollegeHacker", "TourGuideDefaultName", "Ski");
}

void ACHTourGuideNPC::BeginPlay()
{
	Super::BeginPlay();
}

void ACHTourGuideNPC::OnHatChaseResolved(const bool bInPlayerKeptBoard, const bool bInHatReturned)
{
	bPlayerKeptBoard = bInPlayerKeptBoard;
	bHatReturned = bInHatReturned;
	bIsSaltyAboutBoard = bInPlayerKeptBoard;
	if (RecruitState == ECHRecruitState::Stranger)
	{
		RecruitState = ECHRecruitState::MetAfterChase;
	}
}

bool ACHTourGuideNPC::CanBeRecruited() const
{
	return RecruitState == ECHRecruitState::MetAfterChase && bHatReturned;
}

bool ACHTourGuideNPC::TryRecruit()
{
	if (!CanBeRecruited())
	{
		return false;
	}
	RecruitState = ECHRecruitState::Recruited;
	OnRecruited.Broadcast(this);
	return true;
}

bool ACHTourGuideNPC::StartCampusTour()
{
	if (RecruitState != ECHRecruitState::Recruited && RecruitState != ECHRecruitState::Touring)
	{
		return false;
	}
	RecruitState = ECHRecruitState::Touring;
	OnTourStarted.Broadcast(this);
	return true;
}

void ACHTourGuideNPC::EndCampusTour()
{
	if (RecruitState != ECHRecruitState::Touring)
	{
		return;
	}
	// Return to a hangout. Never add a "seek the player" goal.
	RecruitState = ECHRecruitState::Recruited;
	OnTourEnded.Broadcast(this);
}
