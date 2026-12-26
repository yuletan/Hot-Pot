--!strict
-- Shared Luau Type Definitions for Imperial Hot Pot Tycoon (v1.0)

export type StaffRole = "Server" | "Cook" | "Manager" | "Performer"
export type Rarity = "Common" | "Rare" | "Epic" | "Legendary" | "Mythic"
export type LogisticsLane = "Road" | "Canal" | "Air" | "Orbital"
export type ZoneId = "Zone1A" | "Zone1B" | "Zone2" | "Zone3"
export type RoomType = "Normal" | "Booth" | "VIP" | "Banquet" | "Rooftop" | "Presidential"
export type PerkType = "FoamSkim" | "BrothRefill" | "BoilOverSave" | "CompanionBear" | "BirthdaySwarm"

export type SettingsData = {
	MusicVolume: number,
	SFXVolume: number,
	LowFXMode: boolean,
}

export type StaffInventory = {
	Server: { [number]: number },
	Cook: { [number]: number },
	Manager: { [number]: number },
	Performer: { [number]: number },
}

export type PlayerProfile = {
	SchemaVersion: number,
	Cash: number,
	SuppliesInKitchen: number,
	PendingCashAtCashier: number,
	StarRating: number,
	StarXP: number,
	LastLogoutUnix: number,
	RollingCashPerMin: number,
	Experiments: { [string]: string },
	TutorialCompleted: boolean,
	TutorialStep: number,
	UnlockedPads: { [string]: boolean },
	Suppliers: { [number]: number },
	Staff: StaffInventory,
	FoodMastery: { [string]: number },
	DiscoveredPots: { [number]: boolean },
	SpiceBestStreak: number,
	ReviewsSubmitted: number,
	ReviewScoreSum: number,
	ReviewCount: number,
	Zone1BFirstMergesCount: number,
	SpawnerPurchaseCounts: { [string]: number },
	GamepassesOwned: { [string]: boolean },
	PlaytimeDayKey: string,
	PlaytimeTodaySec: number,
	TotalPlaytimeSec: number,
	FirstJoinUnix: number,
	SessionsCount: number,
	TotalCustomersServed: number,
	TotalDishesServed: number,
	LifetimeCashEarned: number,
	TotalMerges: number,
	ActivityCounts: { [string]: number },
	ClaimedPlaytimeRewards: { [string]: boolean },
	ActiveTempBuffs: {
		DoubleCustomersUntil: number?,
		SpeedBoostUntil: number?,
		SpeedBoostMult: number?,
	},
	Settings: SettingsData,
}

export type MergeEventPayload = {
	Category: "Supplier" | "Staff",
	Role: StaffRole?,
	FromTier: number,
	ToTier: number,
	UnitName: string,
	CascadeDepth: number,
}

export type OfflineSummary = {
	AwaySeconds: number,
	EarnedCash: number,
	RateMultiplier: number,
	CapHours: number,
}

return {}
