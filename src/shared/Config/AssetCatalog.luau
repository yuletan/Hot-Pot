--!strict
-- Canonical 84-Asset 4-LOD (VL / L / M / H) Catalog for Imperial Hot Pot Tycoon (v1.0)
-- Every asset originates from assets/ai_batches/batch_a..batch_e (336 verified .glb files total).
-- Supports pure Lune unit tests (zero Roblox-global dependency) plus runtime Roblox ModelAssets LOD lookup.

local AssetCatalog = {}

export type LODTier = "VL" | "L" | "M" | "H"

export type AssetEntry = {
	Id: string,
	Batch: "A" | "B" | "C" | "D" | "E" | "V2" | "V21" | "V22",
	Category: string,
	SizeStuds: { number }, -- { X, Y, Z } measured from M-LOD GLB
	Tris: { VL: number, L: number, M: number, H: number },
	FallbackColorHex: string,
	PivotNote: string?,
	Archived: boolean?,
}

AssetCatalog.LOD_TIERS = { "VL", "L", "M", "H" } :: { LODTier }

local FALLBACK_ORDERS: { [string]: { LODTier } } = {
	VL = { "VL", "L", "M", "H" },
	L = { "L", "VL", "M", "H" },
	M = { "M", "L", "H", "VL" },
	H = { "H", "M", "L", "VL" },
}

AssetCatalog.Entries = {
	-- ==================== BATCH A (22): Interior Arch, Carpets, Screens, Elevators, Lighting & Rooftop ====================
	{ Id = "Arch_GrandStaircase", Batch = "A", Category = "Architecture", SizeStuds = { 7.0, 17.83, 16.0 }, Tris = { VL = 264, L = 980, M = 3020, H = 12008 }, FallbackColorHex = "6A1A14" },
	{ Id = "Arch_ImperialColumn", Batch = "A", Category = "Architecture", SizeStuds = { 2.0, 13.5, 2.0 }, Tris = { VL = 304, L = 976, M = 2552, H = 13700 }, FallbackColorHex = "8B1E14" },
	{ Id = "Arch_MezzanineRailing", Batch = "A", Category = "Architecture", SizeStuds = { 10.0, 3.4, 0.8 }, Tris = { VL = 270, L = 986, M = 1666, H = 9642 }, FallbackColorHex = "B38632" },
	{ Id = "Arch_WallMoonGateArch", Batch = "A", Category = "Architecture", SizeStuds = { 12.0, 13.5, 1.4 }, Tris = { VL = 332, L = 1060, M = 3716, H = 13160 }, FallbackColorHex = "8B1E14" },
	{ Id = "Arch_WallSolidPanel", Batch = "A", Category = "Architecture", SizeStuds = { 12.0, 13.5, 1.0 }, Tris = { VL = 108, L = 600, M = 3064, H = 13384 }, FallbackColorHex = "E9DAC8" },
	{ Id = "Arch_WallWindowPanel", Batch = "A", Category = "Architecture", SizeStuds = { 12.0, 13.5, 1.0 }, Tris = { VL = 308, L = 1000, M = 3792, H = 13368 }, FallbackColorHex = "D8C4AE" },
	{ Id = "Carpet_BanquetDragonRug", Batch = "A", Category = "Carpet", SizeStuds = { 15.5, 0.18, 15.5 }, Tris = { VL = 338, L = 1062, M = 3678, H = 12118 }, FallbackColorHex = "9E2218" },
	{ Id = "Carpet_HallRunner", Batch = "A", Category = "Carpet", SizeStuds = { 6.0, 0.15, 14.0 }, Tris = { VL = 216, L = 980, M = 3342, H = 13282 }, FallbackColorHex = "A62319" },
	{ Id = "Carpet_VIPRoundRug", Batch = "A", Category = "Carpet", SizeStuds = { 10.0, 0.15, 10.0 }, Tris = { VL = 282, L = 758, M = 2182, H = 8710 }, FallbackColorHex = "8B1E14" },
	{ Id = "Decor_GuardianFuLion", Batch = "A", Category = "Decor", SizeStuds = { 3.0, 4.8, 4.2 }, Tris = { VL = 326, L = 1084, M = 3618, H = 13662 }, FallbackColorHex = "D9B25F" },
	{ Id = "Decor_NeonStorefrontSign", Batch = "A", Category = "Decor", SizeStuds = { 14.0, 4.2, 1.4 }, Tris = { VL = 306, L = 1062, M = 3690, H = 13186 }, FallbackColorHex = "F5B841" },
	{ Id = "Decor_OperaWallBanner", Batch = "A", Category = "Decor", SizeStuds = { 3.2, 7.5, 0.4 }, Tris = { VL = 290, L = 842, M = 3428, H = 13852 }, FallbackColorHex = "B32419" },
	{ Id = "Elev_GoldLanternCab", Batch = "A", Category = "Elevator", SizeStuds = { 6.4, 9.5, 6.4 }, Tris = { VL = 328, L = 1064, M = 3468, H = 13272 }, FallbackColorHex = "F5B841" },
	{ Id = "Elev_ShaftTower", Batch = "A", Category = "Elevator", SizeStuds = { 7.5, 29.0, 7.5 }, Tris = { VL = 276, L = 720, M = 3356, H = 10396 }, FallbackColorHex = "5A1812" },
	{ Id = "Elev_SlidingDoors", Batch = "A", Category = "Elevator", SizeStuds = { 5.2, 7.6, 0.8 }, Tris = { VL = 320, L = 1000, M = 2992, H = 11676 }, FallbackColorHex = "D4A036" },
	{ Id = "Light_ImperialChandelier", Batch = "A", Category = "Lighting", SizeStuds = { 5.8, 4.6, 5.8 }, Tris = { VL = 320, L = 1096, M = 3790, H = 13438 }, FallbackColorHex = "F5B841" },
	{ Id = "Light_WallLanternSconce", Batch = "A", Category = "Lighting", SizeStuds = { 1.8, 3.2, 2.2 }, Tris = { VL = 198, L = 466, M = 3280, H = 8348 }, FallbackColorHex = "F59E2D" },
	{ Id = "Roof_ArchedKoiBridge", Batch = "A", Category = "Rooftop", SizeStuds = { 12.0, 3.6, 4.2 }, Tris = { VL = 264, L = 1096, M = 3620, H = 12396 }, FallbackColorHex = "8B1E14" },
	{ Id = "Roof_KoiPondBasin", Batch = "A", Category = "Rooftop", SizeStuds = { 14.0, 1.8, 10.0 }, Tris = { VL = 350, L = 1100, M = 3630, H = 12846 }, FallbackColorHex = "2B7B9B" },
	{ Id = "Roof_PagodaGazebo", Batch = "A", Category = "Rooftop", SizeStuds = { 13.5, 11.5, 13.5 }, Tris = { VL = 330, L = 1082, M = 3782, H = 13546 }, FallbackColorHex = "257A54" },
	{ Id = "Screen_CarvedPrivacyShield", Batch = "A", Category = "Screen", SizeStuds = { 8.4, 6.8, 1.2 }, Tris = { VL = 336, L = 1024, M = 3700, H = 13700 }, FallbackColorHex = "5E3524" },
	{ Id = "Screen_FrostedLatticeDivider", Batch = "A", Category = "Screen", SizeStuds = { 7.5, 6.5, 0.9 }, Tris = { VL = 284, L = 760, M = 1940, H = 9764 }, FallbackColorHex = "8B1E14" },

	-- ==================== BATCH B (20): Modular Tables, Separate Seats & Functional Stations ====================
	{ Id = "Seat_BanquetDragonChair", Batch = "B", Category = "Seat", SizeStuds = { 2.7, 4.8, 2.8 }, Tris = { VL = 344, L = 1086, M = 3632, H = 13188 }, FallbackColorHex = "8B1E14" },
	{ Id = "Seat_LacquerDiningChair", Batch = "B", Category = "Seat", SizeStuds = { 2.2, 3.8, 2.3 }, Tris = { VL = 216, L = 506, M = 2540, H = 9224 }, FallbackColorHex = "7A1C15" },
	{ Id = "Seat_RedVelvetBoothBench", Batch = "B", Category = "Seat", SizeStuds = { 6.2, 4.6, 2.8 }, Tris = { VL = 96, L = 508, M = 2300, H = 9376 }, FallbackColorHex = "A01F16" },
	{ Id = "Seat_StarterStool", Batch = "B", Category = "Seat", SizeStuds = { 1.9, 2.0, 1.9 }, Tris = { VL = 224, L = 640, M = 2128, H = 7840 }, FallbackColorHex = "6E3524" },
	{ Id = "Seat_VIPVelvetChair", Batch = "B", Category = "Seat", SizeStuds = { 2.5, 4.4, 2.6 }, Tris = { VL = 326, L = 946, M = 3252, H = 12076 }, FallbackColorHex = "9E1E16" },
	{ Id = "Station_BianLianStage", Batch = "B", Category = "Station", SizeStuds = { 13.5, 11.0, 8.5 }, Tris = { VL = 340, L = 1076, M = 3716, H = 13860 }, FallbackColorHex = "8B1E14" },
	{ Id = "Station_CashierCounter", Batch = "B", Category = "Station", SizeStuds = { 7.6, 4.6, 3.4 }, Tris = { VL = 296, L = 676, M = 3696, H = 11048 }, FallbackColorHex = "8B1E14" },
	{ Id = "Station_DIYSauceBar", Batch = "B", Category = "Station", SizeStuds = { 8.2, 7.6, 3.8 }, Tris = { VL = 328, L = 1020, M = 3652, H = 13968 }, FallbackColorHex = "9E251A" },
	{ Id = "Station_IntakeConveyor", Batch = "B", Category = "Station", SizeStuds = { 10.5, 5.2, 3.4 }, Tris = { VL = 318, L = 1036, M = 3416, H = 12008 }, FallbackColorHex = "4D535B" },
	{ Id = "Station_KitchenPassRange", Batch = "B", Category = "Station", SizeStuds = { 9.2, 9.2, 4.0 }, Tris = { VL = 344, L = 1088, M = 3732, H = 12808 }, FallbackColorHex = "A6ADB5" },
	{ Id = "Station_NailSalonDesk", Batch = "B", Category = "Station", SizeStuds = { 5.8, 4.8, 3.2 }, Tris = { VL = 328, L = 1046, M = 3776, H = 12488 }, FallbackColorHex = "E8B4B8" },
	{ Id = "Station_RobotChargingDock", Batch = "B", Category = "Station", SizeStuds = { 4.2, 4.5, 3.6 }, Tris = { VL = 324, L = 756, M = 3468, H = 10716 }, FallbackColorHex = "3FD8F5" },
	{ Id = "Station_TeaLoungeSet", Batch = "B", Category = "Station", SizeStuds = { 5.6, 2.0, 4.0 }, Tris = { VL = 298, L = 928, M = 3008, H = 9904 }, FallbackColorHex = "70422C" },
	{ Id = "Station_WaitingLoungeBench", Batch = "B", Category = "Station", SizeStuds = { 7.2, 3.4, 2.8 }, Tris = { VL = 184, L = 1020, M = 3784, H = 10008 }, FallbackColorHex = "8B1E14" },
	{ Id = "Station_WaitingSnackCart", Batch = "B", Category = "Station", SizeStuds = { 4.4, 4.4, 2.6 }, Tris = { VL = 336, L = 1072, M = 3780, H = 12536 }, FallbackColorHex = "D4A036" },
	{ Id = "Table_BoothRect", Batch = "B", Category = "Table", SizeStuds = { 4.2, 3.0, 5.8 }, Tris = { VL = 272, L = 1064, M = 3472, H = 10420 }, FallbackColorHex = "683B28" },
	{ Id = "Table_LazySusanBanquet", Batch = "B", Category = "Table", SizeStuds = { 11.5, 3.4, 11.5 }, Tris = { VL = 336, L = 1060, M = 3536, H = 12264 }, FallbackColorHex = "8B1E14" },
	{ Id = "Table_RooftopGardenStone", Batch = "B", Category = "Table", SizeStuds = { 6.8, 3.0, 6.8 }, Tris = { VL = 336, L = 920, M = 3488, H = 11120 }, FallbackColorHex = "C8C4BA" },
	{ Id = "Table_StarterSquare", Batch = "B", Category = "Table", SizeStuds = { 5.2, 3.0, 5.2 }, Tris = { VL = 236, L = 932, M = 3020, H = 11052 }, FallbackColorHex = "7A442E" },
	{ Id = "Table_VIPRound", Batch = "B", Category = "Table", SizeStuds = { 7.2, 3.1, 7.2 }, Tris = { VL = 336, L = 920, M = 3120, H = 10376 }, FallbackColorHex = "5C2B1E" },

	-- ==================== BATCH C (18): 5 Hot Pot Vessels, Hero Dishes, Props, Crates & Pads ====================
	{ Id = "Dish_ImperialDragonTower", Batch = "C", Category = "Dish", SizeStuds = { 3.0, 3.8, 3.0 }, Tris = { VL = 346, L = 1066, M = 3792, H = 13452 }, FallbackColorHex = "F5B841" },
	{ Id = "Dish_KingCrabPlatter", Batch = "C", Category = "Dish", SizeStuds = { 3.2, 1.3, 2.4 }, Tris = { VL = 346, L = 1094, M = 3576, H = 13062 }, FallbackColorHex = "D83B24" },
	{ Id = "Dish_WagyuBeefRose", Batch = "C", Category = "Dish", SizeStuds = { 2.6, 1.2, 2.6 }, Tris = { VL = 236, L = 1076, M = 3720, H = 12516 }, FallbackColorHex = "B32A2A" },
	{ Id = "Pad_DineHerePedestal", Batch = "C", Category = "Pad", SizeStuds = { 3.6, 5.6, 5.2 }, Tris = { VL = 324, L = 1080, M = 3744, H = 10108 }, FallbackColorHex = "3FD8F5" },
	{ Id = "Pad_GreenTycoonBase", Batch = "C", Category = "Pad", SizeStuds = { 4.8, 0.45, 4.8 }, Tris = { VL = 208, L = 568, M = 2680, H = 13192 }, FallbackColorHex = "4EE44E" },
	{ Id = "Pot_01_Single", Batch = "C", Category = "Pot", SizeStuds = { 3.8, 1.6, 3.2 }, Tris = { VL = 220, L = 788, M = 2890, H = 9212 }, FallbackColorHex = "A6ADB5" },
	{ Id = "Pot_02_YinYang", Batch = "C", Category = "Pot", SizeStuds = { 4.2, 1.7, 3.5 }, Tris = { VL = 332, L = 1084, M = 3794, H = 9666 }, FallbackColorHex = "B86E34" },
	{ Id = "Pot_03_QuadGrid", Batch = "C", Category = "Pot", SizeStuds = { 4.4, 1.8, 4.4 }, Tris = { VL = 332, L = 1086, M = 3734, H = 10418 }, FallbackColorHex = "C28E36" },
	{ Id = "Pot_04_NineGridButterBear", Batch = "C", Category = "Pot", SizeStuds = { 4.6, 2.8, 4.6 }, Tris = { VL = 348, L = 1094, M = 3724, H = 12152 }, FallbackColorHex = "B8281D" },
	{ Id = "Pot_05_RoyalDragonBanquet", Batch = "C", Category = "Pot", SizeStuds = { 6.0, 4.4, 5.2 }, Tris = { VL = 344, L = 1092, M = 3738, H = 13896 }, FallbackColorHex = "F5B841" },
	{ Id = "Prop_BirthdayCake", Batch = "C", Category = "Prop", SizeStuds = { 3.6, 3.8, 3.6 }, Tris = { VL = 348, L = 944, M = 3532, H = 12810 }, FallbackColorHex = "FFF1DF" },
	{ Id = "Prop_CashStackBundle", Batch = "C", Category = "Prop", SizeStuds = { 2.2, 0.9, 1.4 }, Tris = { VL = 100, L = 656, M = 1880, H = 5968 }, FallbackColorHex = "4EE44E" },
	{ Id = "Prop_CompanionBearPlushie", Batch = "C", Category = "Prop", SizeStuds = { 2.8, 3.8, 2.5 }, Tris = { VL = 344, L = 976, M = 3786, H = 13868 }, FallbackColorHex = "C68A4A" },
	{ Id = "Prop_CondimentSet", Batch = "C", Category = "Prop", SizeStuds = { 3.8, 1.9, 2.4 }, Tris = { VL = 350, L = 1058, M = 3342, H = 8606 }, FallbackColorHex = "8B1E14" },
	{ Id = "Prop_DeliveryRobot", Batch = "C", Category = "Prop", SizeStuds = { 2.8, 6.2, 2.8 }, Tris = { VL = 316, L = 1092, M = 3450, H = 13854 }, FallbackColorHex = "F2F5F8" },
	{ Id = "Prop_RollingCart", Batch = "C", Category = "Prop", SizeStuds = { 3.8, 4.0, 2.4 }, Tris = { VL = 336, L = 1084, M = 3184, H = 13106 }, FallbackColorHex = "7A442E" },
	{ Id = "Prop_SupplyCrate_Gold2x", Batch = "C", Category = "Prop", SizeStuds = { 3.4, 3.8, 3.4 }, Tris = { VL = 348, L = 1096, M = 3688, H = 11712 }, FallbackColorHex = "F5B841" },
	{ Id = "Prop_SupplyCrate_Std", Batch = "C", Category = "Prop", SizeStuds = { 3.4, 3.2, 3.4 }, Tris = { VL = 348, L = 644, M = 1868, H = 10416 }, FallbackColorHex = "B07A46" },

	-- ==================== BATCH D (23): 13 Supplier Vehicles, 4 Skinned Staff Rigs & 6 Rank Accessories ====================
	{ Id = "Acc_BianLianMask", Batch = "D", Category = "Accessory", SizeStuds = { 1.8, 2.4, 1.0 }, Tris = { VL = 232, L = 1088, M = 3312, H = 12152 }, FallbackColorHex = "C8261E" },
	{ Id = "Acc_DragonCrownRankBadge", Batch = "D", Category = "Accessory", SizeStuds = { 1.9, 1.1, 1.9 }, Tris = { VL = 150, L = 632, M = 2612, H = 7112 }, FallbackColorHex = "F5B841" },
	{ Id = "Acc_FireFan", Batch = "D", Category = "Accessory", SizeStuds = { 2.6, 2.2, 0.35 }, Tris = { VL = 124, L = 412, M = 1756, H = 5924 }, FallbackColorHex = "E04A1D" },
	{ Id = "Acc_GoldenWokLadle", Batch = "D", Category = "Accessory", SizeStuds = { 1.1, 3.4, 1.1 }, Tris = { VL = 188, L = 608, M = 2280, H = 5760 }, FallbackColorHex = "F5B841" },
	{ Id = "Acc_SilverServingTray", Batch = "D", Category = "Accessory", SizeStuds = { 2.4, 0.8, 2.4 }, Tris = { VL = 132, L = 856, M = 2452, H = 6532 }, FallbackColorHex = "DCE3EB" },
	{ Id = "Acc_VIPClipboard", Batch = "D", Category = "Accessory", SizeStuds = { 1.4, 2.0, 0.35 }, Tris = { VL = 120, L = 456, M = 1328, H = 4816 }, FallbackColorHex = "5A3322" },
	{ Id = "StaffAnchor_Lv01_Rookie", Batch = "D", Category = "Staff", SizeStuds = { 3.0, 5.4, 2.0 }, Tris = { VL = 328, L = 700, M = 2378, H = 7146 }, FallbackColorHex = "8B1E14" },
	{ Id = "StaffAnchor_Lv04_ChefExpert", Batch = "D", Category = "Staff", SizeStuds = { 3.2, 5.9, 2.2 }, Tris = { VL = 384, L = 778, M = 2568, H = 7876 }, FallbackColorHex = "FFF8EE" },
	{ Id = "StaffAnchor_Lv07_MasterBianLian", Batch = "D", Category = "Staff", SizeStuds = { 3.6, 6.4, 2.4 }, Tris = { VL = 396, L = 1038, M = 3860, H = 13856 }, FallbackColorHex = "C2251B" },
	{ Id = "StaffAnchor_Lv10_ImperialEmperor", Batch = "D", Category = "Staff", SizeStuds = { 4.0, 6.8, 2.8 }, Tris = { VL = 398, L = 1178, M = 4150, H = 14728 }, FallbackColorHex = "F5B841" },
	{ Id = "Veh_01_WalkerCart", Batch = "D", Category = "Vehicle", SizeStuds = { 2.8, 3.2, 4.2 }, Tris = { VL = 364, L = 884, M = 2964, H = 10896 }, FallbackColorHex = "8B1E14" },
	{ Id = "Veh_02_Bicycle", Batch = "D", Category = "Vehicle", SizeStuds = { 2.4, 3.4, 5.2 }, Tris = { VL = 376, L = 1158, M = 3252, H = 10096 }, FallbackColorHex = "A62319" },
	{ Id = "Veh_03_Car", Batch = "D", Category = "Vehicle", SizeStuds = { 4.8, 4.0, 9.2 }, Tris = { VL = 396, L = 844, M = 3264, H = 11832 }, FallbackColorHex = "8B1E14" },
	{ Id = "Veh_04_SmallTruck", Batch = "D", Category = "Vehicle", SizeStuds = { 5.6, 5.8, 11.2 }, Tris = { VL = 324, L = 876, M = 3244, H = 12292 }, FallbackColorHex = "B32419" },
	{ Id = "Veh_05_RefrigeratedTruck", Batch = "D", Category = "Vehicle", SizeStuds = { 6.2, 6.8, 13.5 }, Tris = { VL = 372, L = 1000, M = 3444, H = 14280 }, FallbackColorHex = "E8EFF5" },
	{ Id = "Veh_06_ContainerTruck", Batch = "D", Category = "Vehicle", SizeStuds = { 6.8, 7.8, 16.5 }, Tris = { VL = 340, L = 1196, M = 3572, H = 12664 }, FallbackColorHex = "245C88" },
	{ Id = "Veh_07_18WheelerRig", Batch = "D", Category = "Vehicle", SizeStuds = { 7.4, 8.6, 22.0 }, Tris = { VL = 392, L = 1200, M = 4160, H = 13516 }, FallbackColorHex = "8B1E14" },
	{ Id = "Veh_08_RiverBoat", Batch = "D", Category = "Vehicle", SizeStuds = { 5.8, 4.6, 12.5 }, Tris = { VL = 396, L = 1168, M = 3992, H = 14160 }, FallbackColorHex = "1F3A52" },
	{ Id = "Veh_09_CargoTrawler", Batch = "D", Category = "Vehicle", SizeStuds = { 6.8, 8.2, 15.5 }, Tris = { VL = 372, L = 904, M = 3140, H = 9708 }, FallbackColorHex = "224466" },
	{ Id = "Veh_10_OceanContainerShip", Batch = "D", Category = "Vehicle", SizeStuds = { 8.5, 10.5, 20.0 }, Tris = { VL = 380, L = 1092, M = 3976, H = 13644 }, FallbackColorHex = "5A1E18" },
	{ Id = "Veh_11_CargoPropPlane", Batch = "D", Category = "Vehicle", SizeStuds = { 14.5, 5.6, 12.0 }, Tris = { VL = 388, L = 1112, M = 3424, H = 13040 }, FallbackColorHex = "DCE3EB" },
	{ Id = "Veh_12_HeavyAirFreighter", Batch = "D", Category = "Vehicle", SizeStuds = { 17.5, 8.8, 15.5 }, Tris = { VL = 380, L = 1192, M = 4092, H = 14572 }, FallbackColorHex = "EDF2F7" },
	{ Id = "Veh_13_CosmicSpaceship", Batch = "D", Category = "Vehicle", SizeStuds = { 14.0, 7.6, 14.0 }, Tris = { VL = 374, L = 1196, M = 4092, H = 14910 }, FallbackColorHex = "7E3AF2" },

	-- ==================== BATCH E (1): Full Night-Market Street & 4-Lane Rear Logistics Map ====================
	{ Id = "Map_NightMarket", Batch = "E", Category = "WorldMap", SizeStuds = { 320.0, 34.55, 230.0 }, Tris = { VL = 9824, L = 24580, M = 63696, H = 138120 }, FallbackColorHex = "362E2C" },

	-- ==================== V2.0 REFERENCED MODULES (9, incl. Archived Giant Roof Koi) ====================
	{ Id = "Elev_TimberGoldShaft", Batch = "V2", Category = "Elevator", SizeStuds = { 7.6, 29.5, 7.6 }, Tris = { VL = 444, L = 1980, M = 7238, H = 112312 }, FallbackColorHex = "5A1812" },
	{ Id = "Station_TimberCashierDesk", Batch = "V2", Category = "Station", SizeStuds = { 7.8, 4.8, 3.4 }, Tris = { VL = 364, L = 922, M = 5772, H = 28204 }, FallbackColorHex = "8B1E14" },
	{ Id = "Station_OpenKitchenPass", Batch = "V2", Category = "Station", SizeStuds = { 9.6, 9.6, 4.2 }, Tris = { VL = 512, L = 2036, M = 7676, H = 68012 }, FallbackColorHex = "A6ADB5" },
	{ Id = "Station_DIYSaucePavilion", Batch = "V2", Category = "Station", SizeStuds = { 8.4, 8.2, 4.0 }, Tris = { VL = 454, L = 1856, M = 6962, H = 66892 }, FallbackColorHex = "9E251A" },
	{ Id = "Station_BianLianOperaStage", Batch = "V2", Category = "Station", SizeStuds = { 14.0, 11.5, 8.5 }, Tris = { VL = 644, L = 2484, M = 9220, H = 159064 }, FallbackColorHex = "8B1E14" },
	{ Id = "Station_NailSalonAlcove", Batch = "V2", Category = "Station", SizeStuds = { 6.0, 5.0, 3.4 }, Tris = { VL = 394, L = 1528, M = 6622, H = 24708 }, FallbackColorHex = "E8B4B8" },
	{ Id = "Station_CourtyardTeaSet", Batch = "V2", Category = "Station", SizeStuds = { 5.8, 2.2, 4.2 }, Tris = { VL = 336, L = 1448, M = 5396, H = 20368 }, FallbackColorHex = "70422C" },
	{ Id = "Struct_TimberColumnLotus", Batch = "V2", Category = "Architecture", SizeStuds = { 2.0, 13.5, 2.0 }, Tris = { VL = 180, L = 780, M = 4508, H = 42524 }, FallbackColorHex = "8B1E14" },
	{ Id = "Decor_GiantRoofKoiSculpture", Batch = "V2", Category = "Decor", SizeStuds = { 14.0, 7.5, 5.0 }, Tris = { VL = 580, L = 2480, M = 8968, H = 120652 }, FallbackColorHex = "F5B841", PivotNote = "base_center", Archived = true },

	-- ==================== V2.1 YU GARDEN STREET DELTA (15 Models / 60 GLBs) ====================
	{ Id = "Shell_PlotFront_12", Batch = "V21", Category = "Architecture", SizeStuds = { 12.0, 13.5, 1.4 }, Tris = { VL = 276, L = 1180, M = 4944, H = 25056 }, FallbackColorHex = "E9DAC8" },
	{ Id = "Wall_L2_PlasterBay_12", Batch = "V21", Category = "Architecture", SizeStuds = { 12.0, 13.5, 1.2 }, Tris = { VL = 132, L = 704, M = 4640, H = 27064 }, FallbackColorHex = "F5EFE6" },
	{ Id = "Wall_L2_TimberWindow_12", Batch = "V21", Category = "Architecture", SizeStuds = { 12.0, 13.5, 1.21 }, Tris = { VL = 336, L = 1728, M = 6680, H = 24252 }, FallbackColorHex = "5A2A1A" },
	{ Id = "Balcony_L2Covered_12", Batch = "V21", Category = "Architecture", SizeStuds = { 12.0, 13.5, 4.6 }, Tris = { VL = 332, L = 2228, M = 9060, H = 43300 }, FallbackColorHex = "6E2418" },
	{ Id = "Wall_L3_FrontScreen_12", Batch = "V21", Category = "Architecture", SizeStuds = { 12.0, 11.0, 2.4 }, Tris = { VL = 400, L = 1652, M = 7192, H = 52068 }, FallbackColorHex = "4A2A1F" },
	{ Id = "Roof_CornerUpturn", Batch = "V21", Category = "Architecture", SizeStuds = { 5.6, 5.2, 5.6 }, Tris = { VL = 276, L = 1368, M = 6640, H = 34780 }, FallbackColorHex = "363B42", PivotNote = "corner_peak_negX_negZ" },
	{ Id = "Prop_LanternRow_12", Batch = "V21", Category = "Lighting", SizeStuds = { 12.0, 2.2, 1.2 }, Tris = { VL = 300, L = 1116, M = 5460, H = 36900 }, FallbackColorHex = "C8261E" },
	{ Id = "Prop_BlossomCluster", Batch = "V21", Category = "Decor", SizeStuds = { 8.0, 7.5, 4.2 }, Tris = { VL = 400, L = 2004, M = 7952, H = 43880 }, FallbackColorHex = "E89AB0" },
	{ Id = "Env_Road_20", Batch = "V21", Category = "WorldMap", SizeStuds = { 22.0, 0.6, 24.0 }, Tris = { VL = 96, L = 392, M = 1488, H = 6976 }, FallbackColorHex = "363332" },
	{ Id = "Env_BollardRow_12", Batch = "V21", Category = "WorldMap", SizeStuds = { 12.0, 2.6, 1.8 }, Tris = { VL = 268, L = 972, M = 3952, H = 28688 }, FallbackColorHex = "5A524B" },
	{ Id = "Veh_AmbientCar", Batch = "V21", Category = "Vehicle", SizeStuds = { 5.6, 4.4, 11.4 }, Tris = { VL = 400, L = 1608, M = 7148, H = 21256 }, FallbackColorHex = "6E7880" },
	{ Id = "Veh_DeliveryScooter", Batch = "V21", Category = "Vehicle", SizeStuds = { 2.4, 3.8, 5.2 }, Tris = { VL = 310, L = 1466, M = 5318, H = 30994 }, FallbackColorHex = "8A4434" },
	{ Id = "Env_Paifang", Batch = "V21", Category = "WorldMap", SizeStuds = { 38.0, 26.0, 8.0 }, Tris = { VL = 928, L = 3962, M = 14942, H = 138334 }, FallbackColorHex = "8B1E14" },
	{ Id = "Env_RearWallGate_12", Batch = "V21", Category = "WorldMap", SizeStuds = { 12.0, 6.8, 1.4 }, Tris = { VL = 256, L = 1296, M = 5120, H = 18792 }, FallbackColorHex = "4D4440" },
	{ Id = "Env_Willow", Batch = "V21", Category = "Decor", SizeStuds = { 11.0, 15.0, 11.0 }, Tris = { VL = 384, L = 1846, M = 8048, H = 56392 }, FallbackColorHex = "4E7D4A" },

	-- ==================== V2.2 RECESSED DINING, BAOJIAN, PAVILION & WATER GARDEN (43 Models / 172 GLBs) ====================
	-- Pack 1: Hollowed Recessed Tables, flange_y0 Pots & Floor 1 Hall Warmth (15)
	{ Id = "Table_CarvedTimber4Seat_v2", Batch = "V22", Category = "Table", SizeStuds = { 5.4, 3.01, 5.4 }, Tris = { VL = 360, L = 1496, M = 5476, H = 28084 }, FallbackColorHex = "683824", PivotNote = "base_center_well_y1.995" },
	{ Id = "Table_BoothTimberRect_v2", Batch = "V22", Category = "Table", SizeStuds = { 5.2, 3.01, 6.01 }, Tris = { VL = 356, L = 1288, M = 4068, H = 31620 }, FallbackColorHex = "683824", PivotNote = "base_center_well_y1.995" },
	{ Id = "Table_VIPRoundLacquer_v2", Batch = "V22", Category = "Table", SizeStuds = { 7.2, 3.11, 7.2 }, Tris = { VL = 372, L = 1792, M = 5532, H = 35228 }, FallbackColorHex = "5C2B1E", PivotNote = "base_center_well_y1.845" },
	{ Id = "Table_LazySusanBanquet_v2", Batch = "V22", Category = "Table", SizeStuds = { 11.5, 3.6, 11.5 }, Tris = { VL = 396, L = 2096, M = 6996, H = 47908 }, FallbackColorHex = "8B1E14", PivotNote = "base_center_well_y1.695_spin_LazySusan_Ring" },
	{ Id = "Table_VerandaGardenStone_v2", Batch = "V22", Category = "Table", SizeStuds = { 6.6, 3.02, 6.6 }, Tris = { VL = 312, L = 1508, M = 5288, H = 30040 }, FallbackColorHex = "C8C4BA", PivotNote = "base_center_well_y1.745" },
	{ Id = "Pot_01_Single_v2", Batch = "V22", Category = "Pot", SizeStuds = { 2.4, 1.1, 2.4 }, Tris = { VL = 232, L = 1016, M = 3864, H = 21576 }, FallbackColorHex = "A6ADB5", PivotNote = "flange_y0" },
	{ Id = "Pot_02_YinYang_v2", Batch = "V22", Category = "Pot", SizeStuds = { 2.4, 1.15, 2.4 }, Tris = { VL = 324, L = 1304, M = 4540, H = 22724 }, FallbackColorHex = "B86E34", PivotNote = "flange_y0" },
	{ Id = "Pot_03_QuadGrid_v2", Batch = "V22", Category = "Pot", SizeStuds = { 2.4, 1.15, 2.4 }, Tris = { VL = 340, L = 1212, M = 6256, H = 27164 }, FallbackColorHex = "C28E36", PivotNote = "flange_y0" },
	{ Id = "Pot_04_NineGridButterBear_v2", Batch = "V22", Category = "Pot", SizeStuds = { 2.4, 1.7, 2.4 }, Tris = { VL = 396, L = 1508, M = 7376, H = 32104 }, FallbackColorHex = "B8281D", PivotNote = "flange_y0" },
	{ Id = "Pot_05_RoyalDragonBanquet_v2", Batch = "V22", Category = "Pot", SizeStuds = { 2.4, 2.0, 2.4 }, Tris = { VL = 376, L = 1524, M = 7716, H = 34700 }, FallbackColorHex = "F5B841", PivotNote = "flange_y0" },
	{ Id = "Screen_GeduanLow_8", Batch = "V22", Category = "Screen", SizeStuds = { 8.0, 4.2, 0.6 }, Tris = { VL = 192, L = 1128, M = 5040, H = 20688 }, FallbackColorHex = "5E3524" },
	{ Id = "Shelf_Bogujia_7", Batch = "V22", Category = "Decor", SizeStuds = { 7.0, 7.0, 1.4 }, Tris = { VL = 384, L = 1672, M = 6252, H = 32548 }, FallbackColorHex = "5E3524" },
	{ Id = "Struct_BoothArch", Batch = "V22", Category = "Architecture", SizeStuds = { 10.8, 9.0, 6.4 }, Tris = { VL = 356, L = 1772, M = 5388, H = 30972 }, FallbackColorHex = "8B1E14" },
	{ Id = "Prop_IngredientRack_3Tier", Batch = "V22", Category = "Prop", SizeStuds = { 1.1, 3.4, 2.4 }, Tris = { VL = 264, L = 1220, M = 5224, H = 19312 }, FallbackColorHex = "70422C" },
	{ Id = "Floor_InlayMat_10", Batch = "V22", Category = "Carpet", SizeStuds = { 10.0, 0.10, 10.0 }, Tris = { VL = 64, L = 244, M = 980, H = 4436 }, FallbackColorHex = "A62319" },

	-- Pack 2: Floor 2 Enclosed Baojian (10.0 studs) & Floor 3 Presidential Water Pavilion (15)
	{ Id = "Wall_Baojian_Solid_11", Batch = "V22", Category = "Architecture", SizeStuds = { 11.0, 10.0, 0.6 }, Tris = { VL = 144, L = 864, M = 3588, H = 13224 }, FallbackColorHex = "E9DAC8" },
	{ Id = "Wall_Baojian_Half_5p5", Batch = "V22", Category = "Architecture", SizeStuds = { 5.5, 10.0, 0.6 }, Tris = { VL = 172, L = 888, M = 3332, H = 9464 }, FallbackColorHex = "E9DAC8" },
	{ Id = "Wall_Baojian_DoorBay_11", Batch = "V22", Category = "Architecture", SizeStuds = { 11.0, 10.0, 0.8 }, Tris = { VL = 236, L = 1148, M = 4916, H = 13244 }, FallbackColorHex = "6E2418" },
	{ Id = "Struct_BaojianPost", Batch = "V22", Category = "Architecture", SizeStuds = { 0.9, 10.2, 0.9 }, Tris = { VL = 96, L = 360, M = 2072, H = 4584 }, FallbackColorHex = "5A1812" },
	{ Id = "Sign_BaojianPlaque", Batch = "V22", Category = "Decor", SizeStuds = { 5.0, 1.6, 0.3 }, Tris = { VL = 118, L = 558, M = 2486, H = 6566 }, FallbackColorHex = "F5B841" },
	{ Id = "Cabinet_Beicantai", Batch = "V22", Category = "Decor", SizeStuds = { 6.0, 3.4, 1.6 }, Tris = { VL = 234, L = 1120, M = 4716, H = 10284 }, FallbackColorHex = "5C2B1E" },
	{ Id = "Decor_CalligraphyScrollPair", Batch = "V22", Category = "Decor", SizeStuds = { 6.0, 5.0, 0.2 }, Tris = { VL = 124, L = 540, M = 2076, H = 5628 }, FallbackColorHex = "FFF8EE" },
	{ Id = "Decor_PotBamboo", Batch = "V22", Category = "Decor", SizeStuds = { 2.0, 6.0, 2.0 }, Tris = { VL = 292, L = 1168, M = 4370, H = 16992 }, FallbackColorHex = "467A42" },
	{ Id = "Screen_LatticeSlidingDoor_v2", Batch = "V22", Category = "Screen", SizeStuds = { 8.0, 8.8, 0.8 }, Tris = { VL = 248, L = 1384, M = 5864, H = 15912 }, FallbackColorHex = "8B1E14", PivotNote = "split_Leaf_Left_Leaf_Right" },
	{ Id = "Pav_Plinth", Batch = "V22", Category = "Rooftop", SizeStuds = { 24.0, 1.2, 22.0 }, Tris = { VL = 276, L = 1092, M = 5460, H = 77964 }, FallbackColorHex = "D4CEC4" },
	{ Id = "Pav_RoofDoubleEave", Batch = "V22", Category = "Rooftop", SizeStuds = { 27.0, 9.0, 25.0 }, Tris = { VL = 860, L = 3564, M = 14948, H = 139880 }, FallbackColorHex = "333B42" },
	{ Id = "Pav_Wall_12", Batch = "V22", Category = "Rooftop", SizeStuds = { 12.0, 10.0, 0.8 }, Tris = { VL = 324, L = 1464, M = 6696, H = 27520 }, FallbackColorHex = "8B1E14" },
	{ Id = "Pav_Wall_7", Batch = "V22", Category = "Rooftop", SizeStuds = { 7.0, 10.0, 0.8 }, Tris = { VL = 272, L = 1152, M = 4960, H = 16144 }, FallbackColorHex = "8B1E14" },
	{ Id = "Pav_DoorSet_8", Batch = "V22", Category = "Rooftop", SizeStuds = { 8.0, 10.0, 1.0 }, Tris = { VL = 260, L = 1532, M = 7284, H = 19980 }, FallbackColorHex = "8B1E14", PivotNote = "split_Door_Left_Door_Right" },
	{ Id = "Pav_MoonWindow_8", Batch = "V22", Category = "Rooftop", SizeStuds = { 8.0, 10.0, 0.8 }, Tris = { VL = 332, L = 1636, M = 6392, H = 43580 }, FallbackColorHex = "8B1E14" },

	-- Pack 3: Floor 3 Water Garden, Alcoves, Moon Gate & Rockery (13)
	{ Id = "Pond_CurbStraight_8", Batch = "V22", Category = "Rooftop", SizeStuds = { 8.0, 1.2, 1.2 }, Tris = { VL = 68, L = 608, M = 2908, H = 34460 }, FallbackColorHex = "8A8780" },
	{ Id = "Pond_CurbCorner", Batch = "V22", Category = "Rooftop", SizeStuds = { 1.6, 1.4, 1.6 }, Tris = { VL = 98, L = 688, M = 1904, H = 19744 }, FallbackColorHex = "8A8780" },
	{ Id = "Roof_ArchedKoiBridge_v2", Batch = "V22", Category = "Rooftop", SizeStuds = { 11.0, 3.0, 6.0 }, Tris = { VL = 400, L = 1852, M = 8636, H = 71116 }, FallbackColorHex = "8B1E14" },
	{ Id = "Pond_LotusKoiCluster", Batch = "V22", Category = "Rooftop", SizeStuds = { 4.0, 0.8, 4.0 }, Tris = { VL = 312, L = 1490, M = 6332, H = 62732 }, FallbackColorHex = "3B8244" },
	{ Id = "Garden_VerandaAlcove", Batch = "V22", Category = "Rooftop", SizeStuds = { 12.0, 10.0, 11.5 }, Tris = { VL = 462, L = 2400, M = 9800, H = 76040 }, FallbackColorHex = "6E2418" },
	{ Id = "Garden_MoonGateWall", Batch = "V22", Category = "Rooftop", SizeStuds = { 14.0, 11.0, 1.2 }, Tris = { VL = 310, L = 1418, M = 5854, H = 35334 }, FallbackColorHex = "ECE6DA" },
	{ Id = "Garden_TaihuRockery_L", Batch = "V22", Category = "Rooftop", SizeStuds = { 8.0, 7.0, 8.0 }, Tris = { VL = 320, L = 1664, M = 7600, H = 89992 }, FallbackColorHex = "7A7872" },
	{ Id = "Garden_StoneLantern", Batch = "V22", Category = "Lighting", SizeStuds = { 1.8, 4.2, 1.8 }, Tris = { VL = 196, L = 888, M = 3348, H = 24416 }, FallbackColorHex = "A6A29A" },
	{ Id = "Garden_BambooClump", Batch = "V22", Category = "Decor", SizeStuds = { 4.0, 9.0, 3.0 }, Tris = { VL = 324, L = 1668, M = 7556, H = 39292 }, FallbackColorHex = "467A42" },
	{ Id = "Garden_StoneBasinCascade", Batch = "V22", Category = "Rooftop", SizeStuds = { 4.0, 3.0, 3.0 }, Tris = { VL = 272, L = 1228, M = 5588, H = 60040 }, FallbackColorHex = "8A8780" },
	{ Id = "Garden_MapleTree", Batch = "V22", Category = "Decor", SizeStuds = { 7.0, 9.0, 7.0 }, Tris = { VL = 354, L = 1898, M = 7840, H = 92416 }, FallbackColorHex = "B33224" },
	{ Id = "Garden_MossRockBed", Batch = "V22", Category = "Decor", SizeStuds = { 8.0, 0.8, 4.0 }, Tris = { VL = 200, L = 948, M = 4120, H = 90088 }, FallbackColorHex = "547A42" },
	{ Id = "Decor_WineJarStack", Batch = "V22", Category = "Decor", SizeStuds = { 3.0, 3.5, 2.0 }, Tris = { VL = 256, L = 1024, M = 4928, H = 63088 }, FallbackColorHex = "7A442E" },
}

AssetCatalog.ById = {} :: { [string]: AssetEntry }
for _, entry in ipairs(AssetCatalog.Entries) do
	AssetCatalog.ById[entry.Id] = entry :: AssetEntry
end

function AssetCatalog.Exists(baseId: string): boolean
	return AssetCatalog.ById[baseId] ~= nil
end

function AssetCatalog.Get(baseId: string): AssetEntry?
	return AssetCatalog.ById[baseId]
end

function AssetCatalog.GetModelName(baseId: string, lod: LODTier?): string
	return baseId .. "_" .. (lod or "M")
end

function AssetCatalog.GetPreferredLOD(isLowFX: boolean?, isMobile: boolean?): LODTier
	if isLowFX then
		return "VL"
	elseif isMobile then
		return "L"
	end
	return "M"
end

function AssetCatalog.GetFallbackOrder(preferred: LODTier?): { LODTier }
	local key = preferred or "M"
	return FALLBACK_ORDERS[key] or FALLBACK_ORDERS.M
end

-- Resolves an imported Roblox Model/BasePart template from ReplicatedStorage.ModelAssets
-- trying <baseId>_<preferred> -> fallback LODs -> bare <baseId>.
function AssetCatalog.FindTemplate(modelAssetsFolder: any, baseId: string, preferredLod: LODTier?): any
	if not modelAssetsFolder or type(baseId) ~= "string" or baseId == "" then
		return nil
	end
	if type(modelAssetsFolder.FindFirstChild) ~= "function" then
		return nil
	end
	for _, lod in ipairs(AssetCatalog.GetFallbackOrder(preferredLod)) do
		local found = modelAssetsFolder:FindFirstChild(baseId .. "_" .. lod)
		if found then
			return found
		end
	end
	return modelAssetsFolder:FindFirstChild(baseId)
end

-- Maps served dish rarity/ID to one of the 3 Batch C Hero 3D Dish Platter models
function AssetCatalog.GetHeroDishModel(rarity: string?, dishId: string?): string
	if dishId == "dish_28_dragon_tower" or dishId == "dish_31_phoenix_truffle" or rarity == "Mythic" then
		return "Dish_ImperialDragonTower"
	elseif dishId == "dish_25_king_crab_legs" or dishId == "dish_26_spiny_lobster" or dishId == "dish_18_seafood_platter" or rarity == "Legendary" then
		return "Dish_KingCrabPlatter"
	end
	return "Dish_WagyuBeefRose"
end

return AssetCatalog
