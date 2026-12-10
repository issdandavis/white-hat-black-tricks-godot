#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "CHProloguePlayerController.generated.h"

class UInputMappingContext;
class UInputAction;
struct FInputActionValue;

/**
 * Prologue player controller. Enhanced Input mapping contexts are assigned
 * on a Blueprint subclass (BP_ProloguePlayerController) after you create
 * the assets listed in Config/DefaultInput.ini and README.md.
 *
 * Contexts are swapped as the GameMode advances beats: car ride, phone
 * hack (COD Mobile-style virtual stick on the holographic phone),
 * cyberspace flight, server minigame, then on-foot in the basement.
 */
UCLASS(Blueprintable)
class COLLEGEHACKER_API ACHProloguePlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	ACHProloguePlayerController();

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> CarRideContext;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> PhoneHackContext;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> CyberspaceContext;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> ServerMinigameContext;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> OnFootContext;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputMappingContext> QTEContext;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> MoveAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> LookAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> PhoneInteractAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> ConfirmAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> CancelAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> HackPrimaryAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> HackSecondaryAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> HackBoostAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> ToggleSunglassesAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> QTEButtonXAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> QTEButtonYAction;

	UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> QTEButtonBAction;

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Input")
	void ActivateContext(UInputMappingContext* Context, int32 Priority = 0);

	UFUNCTION(BlueprintCallable, Category = "College Hacker|Input")
	void ClearAllContexts();

protected:
	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;

	void HandleMove(const FInputActionValue& Value);
	void HandleLook(const FInputActionValue& Value);
	void HandlePhoneInteract(const FInputActionValue& Value);
	void HandleConfirm(const FInputActionValue& Value);
	void HandleCancel(const FInputActionValue& Value);
	void HandleHackPrimary(const FInputActionValue& Value);
	void HandleHackSecondary(const FInputActionValue& Value);
	void HandleHackBoost(const FInputActionValue& Value);
	void HandleToggleSunglasses(const FInputActionValue& Value);
	void HandleQTEButtonX(const FInputActionValue& Value);
	void HandleQTEButtonY(const FInputActionValue& Value);
	void HandleQTEButtonB(const FInputActionValue& Value);
};
