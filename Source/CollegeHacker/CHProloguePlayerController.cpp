#include "CHProloguePlayerController.h"
#include "CHPrologueGameMode.h"
#include "CHTypes.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"

ACHProloguePlayerController::ACHProloguePlayerController()
{
	bShowMouseCursor = false;
	DefaultMouseCursor = EMouseCursor::Default;
}

void ACHProloguePlayerController::BeginPlay()
{
	Super::BeginPlay();
	// The GameMode pushes the first context when the car-ride beat starts.
}

void ACHProloguePlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();

	UEnhancedInputComponent* Enhanced = Cast<UEnhancedInputComponent>(InputComponent);
	if (Enhanced == nullptr)
	{
		return;
	}

	if (MoveAction)
	{
		Enhanced->BindAction(MoveAction, ETriggerEvent::Triggered, this, &ACHProloguePlayerController::HandleMove);
	}
	if (LookAction)
	{
		Enhanced->BindAction(LookAction, ETriggerEvent::Triggered, this, &ACHProloguePlayerController::HandleLook);
	}
	if (PhoneInteractAction)
	{
		Enhanced->BindAction(PhoneInteractAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandlePhoneInteract);
	}
	if (ConfirmAction)
	{
		Enhanced->BindAction(ConfirmAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandleConfirm);
	}
	if (CancelAction)
	{
		Enhanced->BindAction(CancelAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandleCancel);
	}
	if (HackPrimaryAction)
	{
		Enhanced->BindAction(HackPrimaryAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandleHackPrimary);
	}
	if (HackSecondaryAction)
	{
		Enhanced->BindAction(HackSecondaryAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandleHackSecondary);
	}
	if (HackBoostAction)
	{
		Enhanced->BindAction(HackBoostAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandleHackBoost);
	}
	if (ToggleSunglassesAction)
	{
		Enhanced->BindAction(ToggleSunglassesAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandleToggleSunglasses);
	}
	if (QTEButtonXAction)
	{
		Enhanced->BindAction(QTEButtonXAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandleQTEButtonX);
	}
	if (QTEButtonYAction)
	{
		Enhanced->BindAction(QTEButtonYAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandleQTEButtonY);
	}
	if (QTEButtonBAction)
	{
		Enhanced->BindAction(QTEButtonBAction, ETriggerEvent::Started, this, &ACHProloguePlayerController::HandleQTEButtonB);
	}
}

void ACHProloguePlayerController::ActivateContext(UInputMappingContext* Context, const int32 Priority)
{
	if (Context == nullptr)
	{
		return;
	}
	if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
	{
		Subsystem->AddMappingContext(Context, Priority);
	}
}

void ACHProloguePlayerController::ClearAllContexts()
{
	if (UEnhancedInputLocalPlayerSubsystem* Subsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
	{
		Subsystem->ClearAllMappings();
	}
}

void ACHProloguePlayerController::HandleMove(const FInputActionValue& Value)
{
	const FVector2D Axis = Value.Get<FVector2D>();
	if (APawn* ControlledPawn = GetPawn())
	{
		const FRotator Yaw(0.0f, GetControlRotation().Yaw, 0.0f);
		const FVector Forward = FRotationMatrix(Yaw).GetUnitAxis(EAxis::X);
		const FVector Right = FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y);
		ControlledPawn->AddMovementInput(Forward, Axis.Y);
		ControlledPawn->AddMovementInput(Right, Axis.X);
	}
}

void ACHProloguePlayerController::HandleLook(const FInputActionValue& Value)
{
	const FVector2D Axis = Value.Get<FVector2D>();
	AddYawInput(Axis.X);
	AddPitchInput(Axis.Y);
}

void ACHProloguePlayerController::HandlePhoneInteract(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyPhoneInteract();
	}
}

void ACHProloguePlayerController::HandleConfirm(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyConfirm();
	}
}

void ACHProloguePlayerController::HandleCancel(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyCancel();
	}
}

void ACHProloguePlayerController::HandleHackPrimary(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyHackPrimary();
	}
}

void ACHProloguePlayerController::HandleHackSecondary(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyHackSecondary();
	}
}

void ACHProloguePlayerController::HandleHackBoost(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyHackBoost();
	}
}

void ACHProloguePlayerController::HandleToggleSunglasses(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyToggleSunglasses();
	}
}

void ACHProloguePlayerController::HandleQTEButtonX(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyQTEButton(ECHQTEButton::X);
	}
}

void ACHProloguePlayerController::HandleQTEButtonY(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyQTEButton(ECHQTEButton::Y);
	}
}

void ACHProloguePlayerController::HandleQTEButtonB(const FInputActionValue& Value)
{
	if (ACHPrologueGameMode* Mode = GetWorld() ? GetWorld()->GetAuthGameMode<ACHPrologueGameMode>() : nullptr)
	{
		Mode->NotifyQTEButton(ECHQTEButton::B);
	}
}

