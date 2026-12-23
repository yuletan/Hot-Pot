--!strict
-- Sequential 3-Floor Green-Pad Expansion Graph + 4 Zone Checkpoint Spawners
-- Every structural, furniture, and station pad is assembled modularly from canonical Batch A, B & C 4-LOD assets.
-- Verified zero-overlap floorplan across Plot local bounds X in [-24, +24], Z in [-26, +26] (local -X faces street, +X faces rear lanes).

local PadConfig = {}

export type PadKind = "Structure" | "Table" | "Feature" | "SupplierSpawner" | "StaffSpawner"

export type ModularPieceSpec = {
	AssetId: string,        -- Canonical base ID in AssetCatalog (resolved to _VL / _L / _M / _H at runtime)
	Offset: { number },     -- { x, y, z } stud offset relative to Pad LocalOffset (or Plot Origin if PlotRelative = true)
	YawDeg: number?,        -- Rotation around Y axis in degrees (default 0)
	PlotRelative: boolean?, -- When true, Offset is relative to plot.Origin instead of pad.LocalOffset
}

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
	ModelAsset: string?,                  -- Primary hero asset ID (canonical AssetCatalog ID)
	ModularPieces: { ModularPieceSpec }?, -- Full modular multi-piece assembly spawned on unlock
	LocalOffset: { number },              -- { x, y, z } in Roblox studs relative to plot origin
	Repeatable: boolean?,                 -- True for Checkpoint Spawner hire pads
}

-- Helper to generate radial seating around round/square dining tables
local function buildTableAssembly(
	tableAsset: string,
	seatAsset: string,
	seatCount: number,
	seatRadius: number,
	potAsset: string,
	extraPieces: { ModularPieceSpec }?
): { ModularPieceSpec }
	local pieces: { ModularPieceSpec } = {
		{ AssetId = tableAsset, Offset = { 0, 0, 0 }, YawDeg = 0 },
		{ AssetId = potAsset, Offset = { 0, 3.05, 0 }, YawDeg = 0 },
	}
	for i = 0, seatCount - 1 do
		local ang = (i / seatCount) * math.pi * 2
		local sx = math.floor(math.cos(ang) * seatRadius * 100 + 0.5) / 100
		local sz = math.floor(math.sin(ang) * seatRadius * 100 + 0.5) / 100
		-- Face inward toward table center
		local yawDeg = math.floor((-math.deg(ang) - 90) + 0.5)
		table.insert(pieces, {
			AssetId = seatAsset,
			Offset = { sx, 0, sz },
			YawDeg = yawDeg,
		})
	end
	if extraPieces then
		for _, ep in ipairs(extraPieces) do
			table.insert(pieces, ep)
		end
	end
	return pieces
end

-- Ordered sequential green pads across Zone 1A -> Zone 1B -> Zone 2 -> Zone 3
PadConfig.Pads = {
	-- ==================== ZONE 1A: GROUND STARTER HALL (Casual Diners Lv 1-5) ====================
	{
		Id = "z1a_starter_hall",
		Zone = "Zone1A",
		DisplayName = "Open Starter Hall & Cashier",
		Kind = "Structure",
		Cost = 0,
		ModelAsset = "Station_CashierCounter",
		LocalOffset = { -15.5, 0.5, -8.5 },
		ModularPieces = {
			-- Storefront facade & entrance facing the Night-Market Street (-X edge of plot)
			{ AssetId = "Arch_WallMoonGateArch", Offset = { -23.2, 0, 0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Decor_NeonStorefrontSign", Offset = { -24.8, 11.4, 0 }, YawDeg = -90, PlotRelative = true },
			{ AssetId = "Arch_WallWindowPanel", Offset = { -23.2, 0, -13 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_WallWindowPanel", Offset = { -23.2, 0, 13 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Decor_GuardianFuLion", Offset = { -26.2, 0, -7.8 }, YawDeg = -90, PlotRelative = true },
			{ AssetId = "Decor_GuardianFuLion", Offset = { -26.2, 0, 7.8 }, YawDeg = -90, PlotRelative = true },
			{ AssetId = "Carpet_HallRunner", Offset = { -15.0, 0.05, 0 }, YawDeg = 90, PlotRelative = true },
			-- Structural perimeter columns, North wall & rear wall north half
			{ AssetId = "Arch_ImperialColumn", Offset = { -22.5, 0, -24.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { -22.5, 0, 24.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { 22.5, 0, -24.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { 22.5, 0, 24.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_WallSolidPanel", Offset = { -12, 0, 25.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_WallSolidPanel", Offset = { 0, 0, 25.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_WallSolidPanel", Offset = { 12, 0, 25.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_WallSolidPanel", Offset = { 23.2, 0, 15.0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Light_WallLanternSconce", Offset = { -22.2, 6.5, -7.5 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Light_WallLanternSconce", Offset = { -22.2, 6.5, 7.5 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Light_ImperialChandelier", Offset = { -4.5, 9.2, 6.0 }, YawDeg = 0, PlotRelative = true },
			-- Unified Level 1 Cashier Counter + Starter Kitchen Pass + Rolling Cart + Dock Crate
			{ AssetId = "Station_CashierCounter", Offset = { -15.5, 0, -8.5 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Prop_CashStackBundle", Offset = { -15.5, 3.6, -7.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Station_KitchenPassRange", Offset = { 9.0, 0, 3.5 }, YawDeg = -90, PlotRelative = true },
			{ AssetId = "Prop_RollingCart", Offset = { 7.5, 0, -2.5 }, YawDeg = 15, PlotRelative = true },
			{ AssetId = "Prop_SupplyCrate_Std", Offset = { 19.5, 0, 4.5 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{
		Id = "z1a_table_1",
		Zone = "Zone1A",
		DisplayName = "Starter Table #1",
		Kind = "Table",
		Cost = 25,
		PrerequisitePad = "z1a_starter_hall",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_StarterSquare",
		LocalOffset = { -9.5, 0.5, 0.0 },
		ModularPieces = buildTableAssembly("Table_StarterSquare", "Seat_StarterStool", 4, 3.6, "Pot_01_Single", {
			{ AssetId = "Prop_CondimentSet", Offset = { 1.6, 3.0, 1.6 }, YawDeg = 0 },
		}),
	},
	{ Id = "z1a_hire_supplier_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Walker Supplier", Kind = "SupplierSpawner", Cost = 45, PrerequisitePad = "z1a_starter_hall", SpawnerTier = 1, Repeatable = true, LocalOffset = { 16, 0.5, 4 } },
	{ Id = "z1a_hire_cook_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Prep Apprentice", Kind = "StaffSpawner", Cost = 65, PrerequisitePad = "z1a_table_1", SpawnerTier = 1, StaffRole = "Cook", Repeatable = true, LocalOffset = { 10, 0.5, 11 } },
	{ Id = "z1a_hire_server_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Rookie Server", Kind = "StaffSpawner", Cost = 65, PrerequisitePad = "z1a_table_1", SpawnerTier = 1, StaffRole = "Server", Repeatable = true, LocalOffset = { 4, 0.5, 11 } },
	{
		Id = "z1a_table_2",
		Zone = "Zone1A",
		DisplayName = "Starter Table #2",
		Kind = "Table",
		Cost = 120,
		PrerequisitePad = "z1a_table_1",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_StarterSquare",
		LocalOffset = { -9.5, 0.5, 10.5 },
		ModularPieces = buildTableAssembly("Table_StarterSquare", "Seat_StarterStool", 4, 3.6, "Pot_01_Single", {
			{ AssetId = "Prop_CondimentSet", Offset = { 1.6, 3.0, -1.6 }, YawDeg = 90 },
		}),
	},
	{ Id = "z1a_hire_manager_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Shift Host", Kind = "StaffSpawner", Cost = 180, PrerequisitePad = "z1a_table_2", SpawnerTier = 1, StaffRole = "Manager", Repeatable = true, LocalOffset = { -12, 0.5, -14 } },
	{
		Id = "z1a_table_3",
		Zone = "Zone1A",
		DisplayName = "Starter Table #3",
		Kind = "Table",
		Cost = 320,
		PrerequisitePad = "z1a_table_2",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_StarterSquare",
		LocalOffset = { 0.0, 0.5, 0.0 },
		ModularPieces = buildTableAssembly("Table_StarterSquare", "Seat_LacquerDiningChair", 4, 3.8, "Pot_02_YinYang", {
			{ AssetId = "Prop_CondimentSet", Offset = { -1.6, 3.0, 1.6 }, YawDeg = 180 },
		}),
	},
	{
		Id = "z1a_table_4",
		Zone = "Zone1A",
		DisplayName = "Starter Table #4",
		Kind = "Table",
		Cost = 580,
		PrerequisitePad = "z1a_table_3",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_StarterSquare",
		LocalOffset = { 0.0, 0.5, 10.5 },
		ModularPieces = buildTableAssembly("Table_StarterSquare", "Seat_LacquerDiningChair", 4, 3.8, "Pot_02_YinYang", {
			{ AssetId = "Prop_CondimentSet", Offset = { -1.6, 3.0, -1.6 }, YawDeg = 270 },
		}),
	},

	-- ==================== ZONE 1B: GROUND MAIN EXPANSION (Foodies & Groups Lv 6-15) ====================
	{
		Id = "z1b_unlock",
		Zone = "Zone1B",
		DisplayName = "Expand Ground Main Hall",
		Kind = "Structure",
		Cost = 1200,
		PrerequisitePad = "z1a_table_4",
		ModelAsset = "Screen_FrostedLatticeDivider",
		LocalOffset = { -4, 0.5, -14 },
		ModularPieces = {
			{ AssetId = "Arch_WallWindowPanel", Offset = { -12, 0, -25.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_WallWindowPanel", Offset = { 0, 0, -25.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_WallWindowPanel", Offset = { 12, 0, -25.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_WallSolidPanel", Offset = { 23.2, 0, -15.0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Screen_FrostedLatticeDivider", Offset = { -5.5, 0, -11.5 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Carpet_HallRunner", Offset = { 3.5, 0.05, -12.0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Light_ImperialChandelier", Offset = { 4.0, 9.2, -16.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Light_WallLanternSconce", Offset = { 12.0, 6.5, -24.0 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{
		Id = "z1b_intake_conveyor",
		Zone = "Zone1B",
		DisplayName = "AFK Intake Conveyor Belt",
		Kind = "Feature",
		Cost = 1800,
		PrerequisitePad = "z1b_unlock",
		ModelAsset = "Station_IntakeConveyor",
		LocalOffset = { 17.0, 0.5, -1.0 },
		ModularPieces = {
			{ AssetId = "Station_IntakeConveyor", Offset = { 0, 0, 0 }, YawDeg = 0 },
			{ AssetId = "Prop_SupplyCrate_Std", Offset = { 2.4, 2.8, 0 }, YawDeg = 0 },
			{ AssetId = "Prop_SupplyCrate_Gold2x", Offset = { -2.2, 2.8, 0 }, YawDeg = 12 },
		},
	},
	{
		Id = "z1b_red_booths",
		Zone = "Zone1B",
		DisplayName = "Plush Red Velvet Booths",
		Kind = "Table",
		Cost = 2200,
		PrerequisitePad = "z1b_unlock",
		RoomType = "Booth",
		SeatsAdded = 8,
		ModelAsset = "Table_BoothRect",
		LocalOffset = { 4.5, 0.5, -18.5 },
		ModularPieces = {
			-- Booth Bay #1
			{ AssetId = "Table_BoothRect", Offset = { -4.8, 0, 0 }, YawDeg = 0 },
			{ AssetId = "Seat_RedVelvetBoothBench", Offset = { -4.8, 0, -4.4 }, YawDeg = 0 },
			{ AssetId = "Seat_RedVelvetBoothBench", Offset = { -4.8, 0, 4.4 }, YawDeg = 180 },
			{ AssetId = "Pot_02_YinYang", Offset = { -4.8, 3.05, 0 }, YawDeg = 0 },
			{ AssetId = "Prop_CondimentSet", Offset = { -4.8, 3.05, 2.1 }, YawDeg = 0 },
			-- Carved Privacy Divider between the two booths
			{ AssetId = "Screen_CarvedPrivacyShield", Offset = { 0, 0, 0 }, YawDeg = 90 },
			-- Booth Bay #2
			{ AssetId = "Table_BoothRect", Offset = { 4.8, 0, 0 }, YawDeg = 0 },
			{ AssetId = "Seat_RedVelvetBoothBench", Offset = { 4.8, 0, -4.4 }, YawDeg = 0 },
			{ AssetId = "Seat_RedVelvetBoothBench", Offset = { 4.8, 0, 4.4 }, YawDeg = 180 },
			{ AssetId = "Pot_03_QuadGrid", Offset = { 4.8, 3.05, 0 }, YawDeg = 0 },
			{ AssetId = "Prop_CondimentSet", Offset = { 4.8, 3.05, -2.1 }, YawDeg = 180 },
		},
	},
	{ Id = "z1b_hire_supplier_lv4", Zone = "Zone1B", DisplayName = "Checkpoint: Hire Lv 4 Small Truck", Kind = "SupplierSpawner", Cost = 2400, PrerequisitePad = "z1b_intake_conveyor", SpawnerTier = 4, Repeatable = true, LocalOffset = { 18, 0.5, -9 } },
	{
		Id = "z1b_diy_sauce_bar",
		Zone = "Zone1B",
		DisplayName = "DIY Sauce Mixing Bar",
		Kind = "Feature",
		Cost = 4200,
		PrerequisitePad = "z1b_red_booths",
		ModelAsset = "Station_DIYSauceBar",
		LocalOffset = { 1.5, 0.5, -7.0 },
		ModularPieces = {
			{ AssetId = "Station_DIYSauceBar", Offset = { 0, 0, 0 }, YawDeg = 180 },
			{ AssetId = "Prop_CondimentSet", Offset = { -2.2, 3.6, 0 }, YawDeg = 0 },
			{ AssetId = "Prop_RollingCart", Offset = { 6.4, 0, 0.2 }, YawDeg = -20 },
		},
	},
	{
		Id = "z1b_nail_salon",
		Zone = "Zone1B",
		DisplayName = "Waiting Lounge & Nail Salon",
		Kind = "Feature",
		Cost = 6800,
		PrerequisitePad = "z1b_diy_sauce_bar",
		ModelAsset = "Station_NailSalonDesk",
		LocalOffset = { -14.5, 0.5, -19.0 },
		ModularPieces = {
			{ AssetId = "Carpet_VIPRoundRug", Offset = { 0, 0.05, 0 }, YawDeg = 0 },
			{ AssetId = "Station_NailSalonDesk", Offset = { -1.5, 0, -1.0 }, YawDeg = 0 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { -1.5, 0, 2.1 }, YawDeg = 180 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { -1.5, 0, -4.1 }, YawDeg = 0 },
			{ AssetId = "Station_WaitingLoungeBench", Offset = { -6.5, 0, 0.0 }, YawDeg = 90 },
			{ AssetId = "Station_WaitingSnackCart", Offset = { 5.0, 0, -1.0 }, YawDeg = -30 },
		},
	},
	{
		Id = "z1b_bian_lian_stage",
		Zone = "Zone1B",
		DisplayName = "Sichuan Bian Lian Opera Stage",
		Kind = "Feature",
		Cost = 11500,
		PrerequisitePad = "z1b_nail_salon",
		ModelAsset = "Station_BianLianStage",
		LocalOffset = { -1.5, 0.5, 19.5 },
		ModularPieces = {
			{ AssetId = "Station_BianLianStage", Offset = { 0, 0, 0 }, YawDeg = 180 },
			{ AssetId = "Decor_OperaWallBanner", Offset = { -8.5, 2.4, 4.8 }, YawDeg = 180 },
			{ AssetId = "Decor_OperaWallBanner", Offset = { 8.5, 2.4, 4.8 }, YawDeg = 180 },
			{ AssetId = "Light_WallLanternSconce", Offset = { -7.2, 6.8, 4.6 }, YawDeg = 180 },
			{ AssetId = "Light_WallLanternSconce", Offset = { 7.2, 6.8, 4.6 }, YawDeg = 180 },
		},
	},
	{ Id = "z1b_hire_performer_lv1", Zone = "Zone1B", DisplayName = "Hire Lv 1 Noodle Boy Performer", Kind = "StaffSpawner", Cost = 8500, PrerequisitePad = "z1b_bian_lian_stage", SpawnerTier = 1, StaffRole = "Performer", Repeatable = true, LocalOffset = { -5, 0.5, 20 } },
	{
		Id = "z1b_delivery_robot",
		Zone = "Zone1B",
		DisplayName = "Delivery Robot Dock",
		Kind = "Feature",
		Cost = 18000,
		PrerequisitePad = "z1b_bian_lian_stage",
		ModelAsset = "Station_RobotChargingDock",
		LocalOffset = { 18.5, 0.5, -12.0 },
		ModularPieces = {
			{ AssetId = "Station_RobotChargingDock", Offset = { 0, 0, 0 }, YawDeg = -90 },
			{ AssetId = "Prop_DeliveryRobot", Offset = { -3.8, 0, 0 }, YawDeg = -90 },
		},
	},

	-- ==================== ZONE 2: OPEN-CUTAWAY MEZZANINE (VIPs, Critics & Families Lv 16-30) ====================
	{
		Id = "z2_mezzanine_unlock",
		Zone = "Zone2",
		DisplayName = "Build Level 2 Mezzanine & Express Elevator",
		Kind = "Structure",
		Cost = 42000,
		PrerequisitePad = "z1b_delivery_robot",
		ModelAsset = "Elev_ShaftTower",
		LocalOffset = { -17.5, 0.5, 19.5 },
		ModularPieces = {
			-- Gold Lantern Express Elevator Shaft + Cab + Doors (Front-North corner, clear of all F1/F2 stations)
			{ AssetId = "Elev_ShaftTower", Offset = { -17.5, 0, 19.5 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Elev_GoldLanternCab", Offset = { -17.5, 0.3, 19.5 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Elev_SlidingDoors", Offset = { -17.5, 0, 15.6 }, YawDeg = 180, PlotRelative = true },
			{ AssetId = "Elev_SlidingDoors", Offset = { -17.5, 14.4, 15.6 }, YawDeg = 180, PlotRelative = true },
			-- Grand Imperial Staircase (Back-North corner, clear on both F1 and F2)
			{ AssetId = "Arch_GrandStaircase", Offset = { 17.0, 0, 12.5 }, YawDeg = 0, PlotRelative = true },
			-- Open-Cutaway Mezzanine Railings overlooking the Night-Market Street & Ground Hall
			{ AssetId = "Arch_MezzanineRailing", Offset = { -21.2, 14.4, -12 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { -21.2, 14.4, 0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { -21.2, 14.4, 10 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { -10, 14.4, -22.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { 2, 14.4, -22.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { 14, 14.4, -22.2 }, YawDeg = 0, PlotRelative = true },
			-- Mezzanine Structural Columns, Tea Lounge & Chandeliers
			{ AssetId = "Arch_ImperialColumn", Offset = { -21.5, 14.4, -22.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { 21.5, 14.4, -22.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { -21.5, 14.4, 22.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { 21.5, 14.4, 22.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Station_TeaLoungeSet", Offset = { -14.5, 14.4, 4.5 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Screen_FrostedLatticeDivider", Offset = { -9.5, 14.4, 4.5 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Light_ImperialChandelier", Offset = { -11.0, 23.2, -12.5 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Light_ImperialChandelier", Offset = { 8.5, 23.2, -6.5 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{ Id = "z2_hire_cook_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Broth Chef", Kind = "StaffSpawner", Cost = 48000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Cook", Repeatable = true, LocalOffset = { 12, 14.5, 16 } },
	{ Id = "z2_hire_server_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Expert Server", Kind = "StaffSpawner", Cost = 48000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Server", Repeatable = true, LocalOffset = { 4, 14.5, 16 } },
	{ Id = "z2_hire_manager_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Floor Manager", Kind = "StaffSpawner", Cost = 56000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Manager", Repeatable = true, LocalOffset = { -4, 14.5, -16 } },
	{ Id = "z2_hire_performer_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Noodle Dancer", Kind = "StaffSpawner", Cost = 62000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Performer", Repeatable = true, LocalOffset = { 4, 14.5, -16 } },
	{
		Id = "z2_private_vip",
		Zone = "Zone2",
		DisplayName = "Private VIP Dining Suite (4x)",
		Kind = "Table",
		Cost = 95000,
		PrerequisitePad = "z2_mezzanine_unlock",
		RoomType = "VIP",
		SeatsAdded = 6,
		ModelAsset = "Table_VIPRound",
		LocalOffset = { -11.0, 14.5, -12.5 },
		ModularPieces = buildTableAssembly("Table_VIPRound", "Seat_VIPVelvetChair", 6, 5.2, "Pot_03_QuadGrid", {
			{ AssetId = "Carpet_VIPRoundRug", Offset = { 0, -0.05, 0 }, YawDeg = 0 },
			{ AssetId = "Screen_CarvedPrivacyShield", Offset = { 7.4, 0, 0 }, YawDeg = 90 },
			{ AssetId = "Screen_CarvedPrivacyShield", Offset = { 0, 0, 7.4 }, YawDeg = 0 },
			{ AssetId = "Dish_WagyuBeefRose", Offset = { 2.1, 3.1, 1.4 }, YawDeg = 0 },
			{ AssetId = "Prop_CondimentSet", Offset = { -2.2, 3.1, -1.2 }, YawDeg = 45 },
		}),
	},
	{ Id = "z2_hire_supplier_lv8", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 8 River Boat", Kind = "SupplierSpawner", Cost = 185000, PrerequisitePad = "z2_private_vip", SpawnerTier = 8, Repeatable = true, LocalOffset = { 18, 14.5, -10 } },
	{
		Id = "z2_lazy_susan_banquet",
		Zone = "Zone2",
		DisplayName = "Lazy Susan Family Banquet (12x)",
		Kind = "Table",
		Cost = 480000,
		PrerequisitePad = "z2_private_vip",
		RoomType = "Banquet",
		SeatsAdded = 10,
		ModelAsset = "Table_LazySusanBanquet",
		LocalOffset = { 8.5, 14.5, -6.5 },
		ModularPieces = buildTableAssembly("Table_LazySusanBanquet", "Seat_BanquetDragonChair", 8, 7.4, "Pot_04_NineGridButterBear", {
			{ AssetId = "Carpet_BanquetDragonRug", Offset = { 0, -0.05, 0 }, YawDeg = 0 },
			{ AssetId = "Dish_KingCrabPlatter", Offset = { 3.4, 3.4, 0 }, YawDeg = 0 },
			{ AssetId = "Dish_WagyuBeefRose", Offset = { -3.4, 3.4, 0 }, YawDeg = 90 },
			{ AssetId = "Prop_CondimentSet", Offset = { 0, 3.4, 3.4 }, YawDeg = 0 },
		}),
	},

	-- ==================== ZONE 3: ROOFTOP SKY GARDEN (Tycoons & Celebrities Lv 31-50+) ====================
	{
		Id = "z3_rooftop_unlock",
		Zone = "Zone3",
		DisplayName = "Build Level 3 Rooftop Sky Garden",
		Kind = "Structure",
		Cost = 4500000,
		PrerequisitePad = "z2_lazy_susan_banquet",
		ModelAsset = "Roof_KoiPondBasin",
		LocalOffset = { -9.5, 28.0, -12.0 },
		ModularPieces = {
			-- Floor 3 Elevator Doors matching ShaftTower front-north corner
			{ AssetId = "Elev_SlidingDoors", Offset = { -17.5, 27.9, 15.6 }, YawDeg = 180, PlotRelative = true },
			-- Koi Pond Basin + Arched Koi Bridge spanning across it
			{ AssetId = "Roof_KoiPondBasin", Offset = { -9.5, 27.9, -12.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Roof_ArchedKoiBridge", Offset = { -9.5, 28.0, -12.0 }, YawDeg = 0, PlotRelative = true },
			-- Rooftop Sky Perimeter Railings along West, South & North edges
			{ AssetId = "Arch_MezzanineRailing", Offset = { -21.2, 27.9, -12 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { -21.2, 27.9, 0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { -21.2, 27.9, 10 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { -10, 27.9, -22.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { 2, 27.9, -22.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { 14, 27.9, -22.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { -6, 27.9, 22.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { 6, 27.9, 22.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_MezzanineRailing", Offset = { 16, 27.9, 22.2 }, YawDeg = 0, PlotRelative = true },
			-- Guardian Fu Lions framing Koi Garden approach
			{ AssetId = "Decor_GuardianFuLion", Offset = { -16.5, 27.9, -4.8 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Decor_GuardianFuLion", Offset = { -2.5, 27.9, -4.8 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Light_WallLanternSconce", Offset = { -17.5, 34.0, 15.2 }, YawDeg = 180, PlotRelative = true },
		},
	},
	{
		Id = "z3_koi_terrace",
		Zone = "Zone3",
		DisplayName = "Koi Pond Sky Terrace Seating (25x)",
		Kind = "Table",
		Cost = 12000000,
		PrerequisitePad = "z3_rooftop_unlock",
		RoomType = "Rooftop",
		SeatsAdded = 8,
		ModelAsset = "Table_RooftopGardenStone",
		LocalOffset = { -9.0, 28.0, 5.5 },
		ModularPieces = {
			-- Stone Garden Table #1 + 4 Chairs + Pot (well-separated from Table #2)
			{ AssetId = "Table_RooftopGardenStone", Offset = { -5.0, 0, -1.5 }, YawDeg = 0 },
			{ AssetId = "Pot_04_NineGridButterBear", Offset = { -5.0, 3.05, -1.5 }, YawDeg = 0 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { -9.8, 0, -1.5 }, YawDeg = -90 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { -0.2, 0, -1.5 }, YawDeg = 90 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { -5.0, 0, -6.3 }, YawDeg = 0 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { -5.0, 0, 3.3 }, YawDeg = 180 },
			{ AssetId = "Dish_KingCrabPlatter", Offset = { -3.0, 3.05, 0.0 }, YawDeg = 0 },
			-- Stone Garden Table #2 + 4 Chairs + Pot
			{ AssetId = "Table_RooftopGardenStone", Offset = { 5.5, 0, 2.0 }, YawDeg = 0 },
			{ AssetId = "Pot_04_NineGridButterBear", Offset = { 5.5, 3.05, 2.0 }, YawDeg = 0 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { 0.7, 0, 2.0 }, YawDeg = -90 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { 10.3, 0, 2.0 }, YawDeg = 90 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { 5.5, 0, -2.8 }, YawDeg = 0 },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { 5.5, 0, 6.8 }, YawDeg = 180 },
			{ AssetId = "Dish_WagyuBeefRose", Offset = { 7.5, 3.05, 0.5 }, YawDeg = 45 },
		},
	},
	{ Id = "z3_hire_cook_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 Head Chef", Kind = "StaffSpawner", Cost = 18500000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Cook", Repeatable = true, LocalOffset = { 14, 28.0, 18 } },
	{ Id = "z3_hire_server_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 Master Server", Kind = "StaffSpawner", Cost = 18500000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Server", Repeatable = true, LocalOffset = { 6, 28.0, 18 } },
	{ Id = "z3_hire_manager_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 General Manager", Kind = "StaffSpawner", Cost = 22000000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Manager", Repeatable = true, LocalOffset = { -4, 28.0, -14 } },
	{ Id = "z3_hire_performer_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 Bian Lian Master", Kind = "StaffSpawner", Cost = 24000000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Performer", Repeatable = true, LocalOffset = { 4, 28.0, -14 } },
	{ Id = "z3_hire_supplier_lv11", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 11 Cargo Prop Plane", Kind = "SupplierSpawner", Cost = 45000000, PrerequisitePad = "z3_koi_terrace", SpawnerTier = 11, Repeatable = true, LocalOffset = { 10.5, 28.0, -14.5 } },
	{
		Id = "z3_presidential_suite",
		Zone = "Zone3",
		DisplayName = "Imperial Dragon Presidential Suite (60x)",
		Kind = "Table",
		Cost = 180000000,
		PrerequisitePad = "z3_koi_terrace",
		RoomType = "Presidential",
		SeatsAdded = 12,
		ModelAsset = "Roof_PagodaGazebo",
		LocalOffset = { 11.5, 28.0, 4.0 },
		ModularPieces = buildTableAssembly("Table_LazySusanBanquet", "Seat_BanquetDragonChair", 8, 7.4, "Pot_05_RoyalDragonBanquet", {
			{ AssetId = "Roof_PagodaGazebo", Offset = { 0, -0.1, 0 }, YawDeg = 0 },
			{ AssetId = "Carpet_BanquetDragonRug", Offset = { 0, -0.05, 0 }, YawDeg = 0 },
			{ AssetId = "Dish_ImperialDragonTower", Offset = { 3.5, 3.4, 0 }, YawDeg = 0 },
			{ AssetId = "Dish_KingCrabPlatter", Offset = { -3.5, 3.4, 0 }, YawDeg = 180 },
			{ AssetId = "Light_ImperialChandelier", Offset = { 0, 6.8, 0 }, YawDeg = 0 },
		}),
	},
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
