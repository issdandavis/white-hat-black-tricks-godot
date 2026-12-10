#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "CHTypes.h"
#include "CHTourGuideNPC.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FCHTourGuideRecruited, ACHTourGuideNPC*, Guide);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FCHTourStarted, ACHTourGuideNPC*, Guide);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FCHTourEnded, ACHTourGuideNPC*, Guide);

/**
 * Recruitable first-year skate kid (default name: Ski). After the Chapter 1
 * hat chase, Jules can recruit Ski as a campus tour guide.
 *
 * Hard Habits rule: Ski never seeks, follows, or stalks the player. A tour
 * starts only when the player asks, follows an authored route, and ends at
 * a stop or when dismissed. Ski then returns to a scheduled hangout
 * (quad rails, rec-room steps) and waits.
 *
 * Ski is a college first-year, 18 or older, never a minor.
 */
UCLASS(Blueprintable)
class COLLEGEHACKER_API ACHTourGuideNPC : public ACharacter
{
	GENERATED_BODY()

public:
	ACHTourGuideNPC();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tour Guide")
	FText DisplayName;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Tour Guide")
	ECHRecruitState RecruitState = ECHRecruitState::Stranger;

	/** True when the B-prompt kick sent the board to Jules. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Tour Guide")
	bool bPlayerKeptBoard = false;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Tour Guide")
	bool bHatReturned = false;

	/** Softened if Jules kept the board; Ski is still recruitable either way. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Tour Guide")
	bool bIsSaltyAboutBoard = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Tour Guide")
	TArray<TObjectPtr<AActor>> TourStops;

	UPROPERTY(BlueprintAssignable, Category = "Tour Guide|Events")
	FCHTourGuideRecruited OnRecruited;

	UPROPERTY(BlueprintAssignable, Category = "Tour Guide|Events")
	FCHTourStarted OnTourStarted;

	UPROPERTY(BlueprintAssignable, Category = "Tour Guide|Events")
	FCHTourEnded OnTourEnded;

	/** Call when the hat-chase QTE (or its fallback tackle) resolves. */
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Tour Guide")
	void OnHatChaseResolved(bool bInPlayerKeptBoard, bool bInHatReturned);

	/** Offer the tour-guide gig. Fails if the chase has not been resolved. */
	UFUNCTION(BlueprintCallable, Category = "College Hacker|Tour Guide")
	bool TryRecruit();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Tour Guide")
	bool StartCampusTour();

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Tour Guide")
	void EndCampusTour();

	UFUNCTION(BlueprintPure, Category = "College Hacker|Tour Guide")
	bool CanBeRecruited() const;

	UFUNCTION(BlueprintPure, Category = "College Hacker|Tour Guide")
	bool IsTouring() const { return RecruitState == ECHRecruitState::Touring; }

protected:
	virtual void BeginPlay() override;
};
