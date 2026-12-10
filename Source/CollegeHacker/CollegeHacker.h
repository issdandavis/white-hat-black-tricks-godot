#pragma once

#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"

/**
 * Runtime game module for the Harbor State College prologue starter kit.
 * This source is unbuilt: compile it on a Windows machine with UE 5.4+ and
 * Visual Studio 2022 (Game development with C++ workload).
 */
class FCollegeHackerModule : public IModuleInterface
{
public:
	virtual void StartupModule() override;
	virtual void ShutdownModule() override;
};
