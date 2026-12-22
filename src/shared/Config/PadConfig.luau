--!strict
-- Sequential 3-Floor Green-Pad Expansion Graph + 4 Zone Checkpoint Spawners

local PadConfig = {}

export type PadKind = "Structure" | "Table" | "Feature" | "SupplierSpawner" | "StaffSpawner"

export type PadSpec = {
	Id: string,
	Zone: "Zone1A" | "Zone1B" | "Zone2" | "Zone3",
	DisplayName: string,
	Kind: PadKind,
	Cost: number,
	PrerequisitePad: string?,
	RoomType: string?,
	SeatsAdded: number?,
	SpawnerTier: number?,
	StaffRole: string?,
	ModelAsset: string?,
	LocalOffset: { number }, -- { x, y, z } in Roblox studs relative to plot origin
	Repeatable: boolean?,    -- True for Checkpoint Spawner hire pads
}

-- Ordered sequential green pads across Zone 1A -> Zone 1B -> Zone 2 -> Zone 3
PadConfig.Pads = {
	-- ==================== ZONE 1A: GROUND STARTER HALL (Casual Diners Lv 1-5) ====================
	{ Id = "z1a_starter_hall", Zone = "Zone1A", DisplayName = "Open Starter Hall & Cashier", Kind = "Structure", Cost = 0, ModelAsset = "Zone1A_StarterHall", LocalOffset = { -16, 0.5, -5 } },
	{ Id = "z1a_table_1", Zone = "Zone1A", DisplayName = "Starter Table #1", Kind = "Table", Cost = 25, PrerequisitePad = "z1a_starter_hall", RoomType = "Normal", SeatsAdded = 4, ModelAsset = "Furn_StarterTable", LocalOffset = { -10, 0.5, 4 } },
	{ Id = "z1a_hire_supplier_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Walker Supplier", Kind = "SupplierSpawner", Cost = 45, PrerequisitePad = "z1a_starter_hall", SpawnerTier = 1, Repeatable = true, LocalOffset = { 16, 0.5, 4 } },
	{ Id = "z1a_hire_cook_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Prep Apprentice", Kind = "StaffSpawner", Cost = 65, PrerequisitePad = "z1a_table_1", SpawnerTier = 1, StaffRole = "Cook", Repeatable = true, LocalOffset = { 10, 0.5, 11 } },
	{ Id = "z1a_hire_server_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Rookie Server", Kind = "StaffSpawner", Cost = 65, PrerequisitePad = "z1a_table_1", SpawnerTier = 1, StaffRole = "Server", Repeatable = true, LocalOffset = { 4, 0.5, 11 } },
	{ Id = "z1a_table_2", Zone = "Zone1A", DisplayName = "Starter Table #2", Kind = "Table", Cost = 120, PrerequisitePad = "z1a_table_1", RoomType = "Normal", SeatsAdded = 4, ModelAsset = "Furn_StarterTable", LocalOffset = { -10, 0.5, 14 } },
	{ Id = "z1a_hire_manager_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Shift Host", Kind = "StaffSpawner", Cost = 180, PrerequisitePad = "z1a_table_2", SpawnerTier = 1, StaffRole = "Manager", Repeatable = true, LocalOffset = { -12, 0.5, -14 } },
	{ Id = "z1a_table_3", Zone = "Zone1A", DisplayName = "Starter Table #3", Kind = "Table", Cost = 320, PrerequisitePad = "z1a_table_2", RoomType = "Normal", SeatsAdded = 4, ModelAsset = "Furn_StarterTable", LocalOffset = { -1, 0.5, 4 } },
	{ Id = "z1a_table_4", Zone = "Zone1A", DisplayName = "Starter Table #4", Kind = "Table", Cost = 580, PrerequisitePad = "z1a_table_3", RoomType = "Normal", SeatsAdded = 4, ModelAsset = "Furn_StarterTable", LocalOffset = { -1, 0.5, 14 } },

	-- ==================== ZONE 1B: GROUND MAIN EXPANSION (Foodies & Groups Lv 6-15) ====================
	{ Id = "z1b_unlock", Zone = "Zone1B", DisplayName = "Expand Ground Main Hall", Kind = "Structure", Cost = 1200, PrerequisitePad = "z1a_table_4", LocalOffset = { -4, 0.5, -14 } },
	{ Id = "z1b_intake_conveyor", Zone = "Zone1B", DisplayName = "AFK Intake Conveyor Belt", Kind = "Feature", Cost = 1800, PrerequisitePad = "z1b_unlock", ModelAsset = "Furn_IntakeConveyor", LocalOffset = { 17, 0.5, -3.5 } },
	{ Id = "z1b_red_booths", Zone = "Zone1B", DisplayName = "Plush Red Velvet Booths", Kind = "Table", Cost = 2200, PrerequisitePad = "z1b_unlock", RoomType = "Booth", SeatsAdded = 8, ModelAsset = "Furn_RedVelvetBooth", LocalOffset = { 2, 0.5, -19 } },
	{ Id = "z1b_hire_supplier_lv4", Zone = "Zone1B", DisplayName = "Checkpoint: Hire Lv 4 Small Truck", Kind = "SupplierSpawner", Cost = 2400, PrerequisitePad = "z1b_intake_conveyor", SpawnerTier = 4, Repeatable = true, LocalOffset = { 18, 0.5, -9 } },
	{ Id = "z1b_diy_sauce_bar", Zone = "Zone1B", DisplayName = "DIY Sauce Mixing Bar", Kind = "Feature", Cost = 4200, PrerequisitePad = "z1b_red_booths", ModelAsset = "Furn_DIYSauceBar", LocalOffset = { 1.5, 0.5, -5.5 } },
	{ Id = "z1b_nail_salon", Zone = "Zone1B", DisplayName = "Waiting Lounge & Nail Salon", Kind = "Feature", Cost = 6800, PrerequisitePad = "z1b_diy_sauce_bar", ModelAsset = "Furn_NailSalonStation", LocalOffset = { -15.5, 0.5, -20 } },
	{ Id = "z1b_bian_lian_stage", Zone = "Zone1B", DisplayName = "Sichuan Bian Lian Opera Stage", Kind = "Feature", Cost = 11500, PrerequisitePad = "z1b_nail_salon", ModelAsset = "Furn_BianLianStage", LocalOffset = { -10.5, 0.5, 20.8 } },
	{ Id = "z1b_hire_performer_lv1", Zone = "Zone1B", DisplayName = "Hire Lv 1 Noodle Boy Performer", Kind = "StaffSpawner", Cost = 8500, PrerequisitePad = "z1b_bian_lian_stage", SpawnerTier = 1, StaffRole = "Performer", Repeatable = true, LocalOffset = { -5, 0.5, 20 } },
	{ Id = "z1b_delivery_robot", Zone = "Zone1B", DisplayName = "Delivery Robot Dock", Kind = "Feature", Cost = 18000, PrerequisitePad = "z1b_bian_lian_stage", ModelAsset = "Prop_DeliveryRobot", LocalOffset = { 15.5, 0.5, -11.5 } },

	-- ==================== ZONE 2: OPEN-CUTAWAY MEZZANINE (VIPs, Critics & Families Lv 16-30) ====================
	{ Id = "z2_mezzanine_unlock", Zone = "Zone2", DisplayName = "Build Level 2 Mezzanine & Express Elevator", Kind = "Structure", Cost = 42000, PrerequisitePad = "z1b_delivery_robot", ModelAsset = "Zone2_MezzanineShell", LocalOffset = { -14.5, 0.5, -17.5 } },
	{ Id = "z2_hire_cook_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Broth Chef", Kind = "StaffSpawner", Cost = 48000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Cook", Repeatable = true, LocalOffset = { 12, 14.5, 16 } },
	{ Id = "z2_hire_server_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Expert Server", Kind = "StaffSpawner", Cost = 48000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Server", Repeatable = true, LocalOffset = { 4, 14.5, 16 } },
	{ Id = "z2_hire_manager_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Floor Manager", Kind = "StaffSpawner", Cost = 56000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Manager", Repeatable = true, LocalOffset = { -4, 14.5, -16 } },
	{ Id = "z2_hire_performer_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Noodle Dancer", Kind = "StaffSpawner", Cost = 62000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Performer", Repeatable = true, LocalOffset = { 4, 14.5, -16 } },
	{ Id = "z2_private_vip", Zone = "Zone2", DisplayName = "Private VIP Dining Suite (4x)", Kind = "Table", Cost = 95000, PrerequisitePad = "z2_mezzanine_unlock", RoomType = "VIP", SeatsAdded = 6, ModelAsset = "Furn_PrivateVIPTable", LocalOffset = { -11, 14.5, 17.5 } },
	{ Id = "z2_hire_supplier_lv8", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 8 River Boat", Kind = "SupplierSpawner", Cost = 185000, PrerequisitePad = "z2_private_vip", SpawnerTier = 8, Repeatable = true, LocalOffset = { 18, 14.5, -10 } },
	{ Id = "z2_lazy_susan_banquet", Zone = "Zone2", DisplayName = "Lazy Susan Family Banquet (12x)", Kind = "Table", Cost = 480000, PrerequisitePad = "z2_private_vip", RoomType = "Banquet", SeatsAdded = 10, ModelAsset = "Furn_LazySusanBanquet", LocalOffset = { 10.5, 14.5, 2 } },

	-- ==================== ZONE 3: ROOFTOP SKY GARDEN (Tycoons & Celebrities Lv 31-50+) ====================
	{ Id = "z3_rooftop_unlock", Zone = "Zone3", DisplayName = "Build Level 3 Rooftop Sky Garden", Kind = "Structure", Cost = 4500000, PrerequisitePad = "z2_lazy_susan_banquet", ModelAsset = "Zone3_RooftopKoiGarden", LocalOffset = { -8.5, 28.0, 2.5 } },
	{ Id = "z3_koi_terrace", Zone = "Zone3", DisplayName = "Koi Pond Sky Terrace Seating (25x)", Kind = "Table", Cost = 12000000, PrerequisitePad = "z3_rooftop_unlock", RoomType = "Rooftop", SeatsAdded = 8, LocalOffset = { -8.5, 28.0, 12 } },
	{ Id = "z3_hire_cook_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 Head Chef", Kind = "StaffSpawner", Cost = 18500000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Cook", Repeatable = true, LocalOffset = { 14, 28.0, 18 } },
	{ Id = "z3_hire_server_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 Master Server", Kind = "StaffSpawner", Cost = 18500000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Server", Repeatable = true, LocalOffset = { 6, 28.0, 18 } },
	{ Id = "z3_hire_manager_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 General Manager", Kind = "StaffSpawner", Cost = 22000000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Manager", Repeatable = true, LocalOffset = { -4, 28.0, -14 } },
	{ Id = "z3_hire_performer_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 Bian Lian Master", Kind = "StaffSpawner", Cost = 24000000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Performer", Repeatable = true, LocalOffset = { 4, 28.0, -14 } },
	{ Id = "z3_hire_supplier_lv11", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 11 Cargo Prop Plane", Kind = "SupplierSpawner", Cost = 45000000, PrerequisitePad = "z3_koi_terrace", SpawnerTier = 11, Repeatable = true, LocalOffset = { 10.5, 28.0, -14.5 } },
	{ Id = "z3_presidential_suite", Zone = "Zone3", DisplayName = "Imperial Dragon Presidential Suite (60x)", Kind = "Table", Cost = 180000000, PrerequisitePad = "z3_koi_terrace", RoomType = "Presidential", SeatsAdded = 12, ModelAsset = "Zone3_PresidentialDragonSuite", LocalOffset = { 9.0, 28.0, 9.0 } },
}

PadConfig.ById = {} :: { [string]: PadSpec }
for _, pad in ipairs(PadConfig.Pads) do
	PadConfig.ById[pad.Id] = pad :: PadSpec
end

-- Helper returning unlocked highest customer level range based on unlocked zones
function PadConfig.GetCustomerLevelRange(unlockedPads: { [string]: boolean }): (number, number)
	if unlockedPads["z3_rooftop_unlock"] then
		return 1, 50
	elseif unlockedPads["z2_mezzanine_unlock"] then
		return 1, 30
	elseif unlockedPads["z1b_unlock"] then
		return 1, 15
	end
	return 1, 5
end

return PadConfig
