--!strict
-- Imperial Hot Pot Tycoon v2.2 — Sequential 3-Floor Green-Pad Expansion Graph (72 × 60 studs, 6 × 5 exact 12-stud bays)
-- * 46 Sequential Unlock Pads at exact v22_layout.json (X, Z) coordinates (0 overlaps, >=1.5-stud clearance, 4.5-stud aisle width)
-- * 16 Repeatable Checkpoint Spawner Pads (Lv 1 / 4 / 8 / 11 Suppliers & Lv 1 / 4 / 7 Staff — TRAP 1 compliant)
-- * 100 Total Seats: Floor 1 (40) + Floor 2 (32, 4 enclosed 10.0-stud Baojian) + Floor 3 (28, 5 veranda alcoves + moated Water Pavilion)
-- * Rebalanced In-Game Pacing Curve (simulated):
--     Floor 1 (Zones 1A+1B, orders 1-22): ~54 min active / ~58 min pure AFK (< 1 hr; Z1B wall $42K, F2 wall $4.5M)
--     Floor 2 (Zone 2, orders 23-34):     +2.67 hrs active / +2.87 hrs AFK (2-3 hrs; F3 wall $18B > first 3 F3 pads)
--     Floor 3 (Zone 3, orders 35-46):     +8.0+ hrs active / +8.7+ hrs AFK (8+ hrs; ~3 days casual w/ capped offline bank)
-- * Plot-local bounds: X in [-36, +36] (-X faces Yu Garden road, +X faces rear freight corridor), Z in [-30, +30].
-- * Floor slabs: F1 Y=0.0, F2 Y=14.5, F3 Y=28.5. Express Elevator fixed at (30, y, -23.5) facing +Z (yaw 180) on all 3 floors.

local PadConfig = {}

export type PadKind = "Structure" | "Table" | "Feature" | "SupplierSpawner" | "StaffSpawner"

export type ModularPieceSpec = {
	AssetId: string,        -- Canonical base ID in AssetCatalog (resolved to _VL / _L / _M / _H at runtime)
	Offset: { number },     -- { x, y, z } stud offset relative to Pad LocalOffset (or Plot Origin if PlotRelative = true)
	YawDeg: number?,        -- Rotation around Y axis in degrees (default 0)
	PlotRelative: boolean?, -- When true, Offset is relative to plot.Origin instead of pad.LocalOffset
	Scale: { number }?,     -- Optional uniform or non-uniform scale { sx, sy, sz } (e.g. recessed pots or compact Beicantai)
	CameraZone: string?,    -- "R1" | "R2" | "R3" | "R4" | "Pavilion" for client camera wall-hide rules
	FloorNum: number?,      -- 1, 2, or 3 for upper-floor hiding
	WallNormal: { number }?, -- Outward facing normal { nx, nz } for camera-facing wall transparency hide
	CreateCollider: boolean?, -- When true, visual mesh is CanCollide=false + invisible solid collider part created
	AnimatedRole: string?,  -- "LazySusan" | "SlidingDoor" | "PavDoor"
}

export type PadSpec = {
	Id: string,
	Order: number?,         -- Canonical v2.2 unlock sequence order (1..46); nil for repeatable checkpoint spawners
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
	LocalOffset: { number },              -- { x, y, z } in Roblox studs relative to plot origin (pad center)
	Repeatable: boolean?,                 -- True for Checkpoint Spawner hire pads
	TableAnchor: { number }?,             -- Optional { x, y, z } plot-relative center for dining tables when pad sits in aisle
}

-- Canonical v2.2 plot geometry constants (shared by PlotService, DiningService, NPCAnimatorController & CameraZoneController)
PadConfig.PLOT_SIZE = { 72, 60 }
PadConfig.FLOOR_Y = { [1] = 0.0, [2] = 14.5, [3] = 28.5 }
PadConfig.CASHIER_COLLECT_POS = { -28.0, 0.5, -15.7 }
PadConfig.ELEVATOR_POS = { 30.0, 0.5, -23.5 }
PadConfig.REAR_DOCK_POS = { 32.5, 0.5, 0.0 }
PadConfig.WALL_HEIGHT = 10.0 -- Locked v2.2 height for Baojian R1-R4 and Floor 3 Water Pavilion

-- Helper: plot-relative radial chairs around hollowed recessed v2.2 dining table
local function tableAt(
	cx: number,
	fy: number,
	cz: number,
	tableAsset: string,
	seatAsset: string,
	seatCount: number,
	seatRadius: number,
	potAsset: string,
	potScale: number,
	potFlangeY: number,
	extraPieces: { ModularPieceSpec }?
): { ModularPieceSpec }
	local pieces: { ModularPieceSpec } = {
		{
			AssetId = tableAsset,
			Offset = { cx, fy, cz },
			YawDeg = 0,
			PlotRelative = true,
			AnimatedRole = if tableAsset == "Table_LazySusanBanquet_v2" then "LazySusan" else nil,
		},
		{
			AssetId = potAsset,
			Offset = { cx, fy + potFlangeY, cz },
			YawDeg = 0,
			PlotRelative = true,
			Scale = { potScale, potScale, potScale },
		},
	}
	for i = 0, seatCount - 1 do
		local ang = (i / seatCount) * math.pi * 2
		local sx = math.floor((cx + math.cos(ang) * seatRadius) * 100 + 0.5) / 100
		local sz = math.floor((cz + math.sin(ang) * seatRadius) * 100 + 0.5) / 100
		local yawDeg = math.floor((-math.deg(ang) - 90) + 0.5)
		table.insert(pieces, {
			AssetId = seatAsset,
			Offset = { sx, fy, sz },
			YawDeg = yawDeg,
			PlotRelative = true,
		})
	end
	if extraPieces then
		for _, ep in ipairs(extraPieces) do
			table.insert(pieces, ep)
		end
	end
	return pieces
end

-- Helper: booth unit (hollowed rectangular table + 2 opposing velvet benches + BoothArch + recessed pot)
local function boothAt(cx: number, cz: number, yawDeg: number, potAsset: string): { ModularPieceSpec }
	local sign = if yawDeg == 180 then -1 else 1
	return {
		{ AssetId = "Table_BoothTimberRect_v2", Offset = { cx, 0, cz }, YawDeg = yawDeg, PlotRelative = true },
		{ AssetId = potAsset, Offset = { cx, 3.01, cz }, YawDeg = yawDeg, PlotRelative = true, Scale = { 1.0, 1.0, 1.0 } },
		{ AssetId = "Seat_RedVelvetBoothBench", Offset = { cx, 0, cz - sign * 3.1 }, YawDeg = yawDeg, PlotRelative = true },
		{ AssetId = "Seat_RedVelvetBoothBench", Offset = { cx, 0, cz + sign * 3.1 }, YawDeg = (yawDeg + 180) % 360, PlotRelative = true },
		{ AssetId = "Struct_BoothArch", Offset = { cx, 0, cz }, YawDeg = yawDeg, PlotRelative = true },
		{ AssetId = "Prop_CondimentSet", Offset = { cx, 3.01, cz + sign * 1.9 }, YawDeg = yawDeg, PlotRelative = true },
	}
end

-- Helper: Floor 2 enclosed 10.0-stud Baojian suite (Camera-zone tagged walls + sliding door + VIP table)
local function baojianRoomPieces(
	zone: string,
	tx: number,
	tz: number,
	wallXWest: number,
	wallXEast: number,
	doorZ: number,
	isSouthHalf: boolean,
	plaqueYaw: number
): { ModularPieceSpec }
	local fy = 14.5
	local midX = (wallXWest + wallXEast) * 0.5
	local wallMidZ = if isSouthHalf then -17.7 else 17.7
	local doorOutNormal = if isSouthHalf then { 0, 1 } else { 0, -1 }
	local backWallZ = if isSouthHalf then -28.7 else 28.7
	local backOutNormal = if isSouthHalf then { 0, -1 } else { 0, 1 }
	local pieces = tableAt(
		tx, fy, tz,
		"Table_VIPRoundLacquer_v2",
		"Seat_VIPVelvetChair", 6, 4.9,
		"Pot_03_QuadGrid_v2", 1.27, 3.11,
		{
			{ AssetId = "Carpet_VIPRoundRug", Offset = { tx, fy + 0.03, tz }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Dish_WagyuBeefRose", Offset = { tx + 2.2, fy + 3.11, tz + 1.1 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Prop_CondimentSet", Offset = { tx - 2.3, fy + 3.11, tz - 1.1 }, YawDeg = 45, PlotRelative = true },
			{ AssetId = "Decor_PotBamboo", Offset = { wallXWest + 2.0, fy, backWallZ + (if isSouthHalf then 2.0 else -2.0) }, YawDeg = 0, PlotRelative = true },
			-- Back solid walls (10.0 studs high, tagged for camera hide)
			{ AssetId = "Wall_Baojian_Solid_11", Offset = { midX - 5.5, fy, backWallZ }, YawDeg = 0, PlotRelative = true, CameraZone = zone, FloorNum = 2, WallNormal = backOutNormal, CreateCollider = true },
			{ AssetId = "Wall_Baojian_Solid_11", Offset = { midX + 5.5, fy, backWallZ }, YawDeg = 0, PlotRelative = true, CameraZone = zone, FloorNum = 2, WallNormal = backOutNormal, CreateCollider = true },
			-- West & East solid walls
			{ AssetId = "Wall_Baojian_Solid_11", Offset = { wallXWest, fy, wallMidZ - 5.5 }, YawDeg = 90, PlotRelative = true, CameraZone = zone, FloorNum = 2, WallNormal = { -1, 0 }, CreateCollider = true },
			{ AssetId = "Wall_Baojian_Solid_11", Offset = { wallXWest, fy, wallMidZ + 5.5 }, YawDeg = 90, PlotRelative = true, CameraZone = zone, FloorNum = 2, WallNormal = { -1, 0 }, CreateCollider = true },
			{ AssetId = "Wall_Baojian_Solid_11", Offset = { wallXEast, fy, wallMidZ - 5.5 }, YawDeg = 90, PlotRelative = true, CameraZone = zone, FloorNum = 2, WallNormal = { 1, 0 }, CreateCollider = true },
			{ AssetId = "Wall_Baojian_Solid_11", Offset = { wallXEast, fy, wallMidZ + 5.5 }, YawDeg = 90, PlotRelative = true, CameraZone = zone, FloorNum = 2, WallNormal = { 1, 0 }, CreateCollider = true },
			-- Corridor wall with open door bay + flanking halves + animated sliding lattice door + plaque
			{ AssetId = "Wall_Baojian_Half_5p5", Offset = { midX - 8.25, fy, doorZ }, YawDeg = 0, PlotRelative = true, CameraZone = zone, FloorNum = 2, WallNormal = doorOutNormal, CreateCollider = true },
			{ AssetId = "Wall_Baojian_DoorBay_11", Offset = { midX, fy, doorZ }, YawDeg = 0, PlotRelative = true, CameraZone = zone, FloorNum = 2, WallNormal = doorOutNormal, CreateCollider = false },
			{ AssetId = "Wall_Baojian_Half_5p5", Offset = { midX + 8.25, fy, doorZ }, YawDeg = 0, PlotRelative = true, CameraZone = zone, FloorNum = 2, WallNormal = doorOutNormal, CreateCollider = true },
			{ AssetId = "Screen_LatticeSlidingDoor_v2", Offset = { midX, fy, doorZ }, YawDeg = 0, PlotRelative = true, CameraZone = zone, FloorNum = 2, AnimatedRole = "SlidingDoor" },
			{ AssetId = "Sign_BaojianPlaque", Offset = { midX, fy + 8.3, doorZ + (if isSouthHalf then 0.55 else -0.55) }, YawDeg = plaqueYaw, PlotRelative = true, CameraZone = zone, FloorNum = 2 },
			-- Corner timber posts
			{ AssetId = "Struct_BaojianPost", Offset = { wallXWest, fy, doorZ }, YawDeg = 0, PlotRelative = true, CameraZone = zone, FloorNum = 2 },
			{ AssetId = "Struct_BaojianPost", Offset = { wallXEast, fy, doorZ }, YawDeg = 0, PlotRelative = true, CameraZone = zone, FloorNum = 2 },
		}
	)
	return pieces
end

-- Helper: Floor 3 covered veranda alcove + recessed stone table + 4 chairs
local function alcoveAt(cx: number, cz: number, yawDeg: number): { ModularPieceSpec }
	local fy = 28.5
	return tableAt(
		cx, fy, cz,
		"Table_VerandaGardenStone_v2",
		"Seat_LacquerDiningChair", 4, 4.1,
		"Pot_04_NineGridButterBear_v2", 1.27, 3.016,
		{
			{ AssetId = "Garden_VerandaAlcove", Offset = { cx, fy, cz }, YawDeg = yawDeg, PlotRelative = true },
			{ AssetId = "Dish_KingCrabPlatter", Offset = { cx + 2.0, fy + 3.016, cz + 0.9 }, YawDeg = 0, PlotRelative = true },
		}
	)
end

-- 46 Sequential Unlock Pads (exact v22_layout.json order & X,Z coordinates) + 16 Repeatable Checkpoint Spawners
PadConfig.Pads = {
	-- ==================== FLOOR 1 / ZONE 1A: STARTER HALL & SOUTH BAYS (Orders 1..12) ====================
	{
		Id = "z1a_starter_hall",
		Order = 1,
		Zone = "Zone1A",
		DisplayName = "Open Starter Hall & Cashier",
		Kind = "Structure",
		Cost = 0,
		ModelAsset = "Station_TimberCashierDesk",
		LocalOffset = { -28.0, 0.5, -3.5 },
		ModularPieces = {
			-- Yu Garden storefront facade facing -X street (5 x 12-stud bays spanning Z in [-30, +30])
			{ AssetId = "Arch_WallMoonGateArch", Offset = { -35.3, 0, 0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Decor_NeonStorefrontSign", Offset = { -36.8, 11.4, 0 }, YawDeg = -90, PlotRelative = true },
			{ AssetId = "Arch_WallWindowPanel", Offset = { -35.3, 0, -12 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_WallWindowPanel", Offset = { -35.3, 0, 12 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_WallWindowPanel", Offset = { -35.3, 0, -24 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Arch_WallWindowPanel", Offset = { -35.3, 0, 24 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Prop_LanternRow_12", Offset = { -36.6, 12.6, -24 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Prop_LanternRow_12", Offset = { -36.6, 12.6, -12 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Prop_LanternRow_12", Offset = { -36.6, 12.6, 0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Prop_LanternRow_12", Offset = { -36.6, 12.6, 12 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Prop_LanternRow_12", Offset = { -36.6, 12.6, 24 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Decor_GuardianFuLion", Offset = { -38.2, 0, -7.8 }, YawDeg = -90, PlotRelative = true },
			{ AssetId = "Decor_GuardianFuLion", Offset = { -38.2, 0, 7.8 }, YawDeg = -90, PlotRelative = true },
			-- Hallway structural columns & carved interior zoning dividers (v22_layout.json COL1..COL4, GS1..GS3, BG1..BG2)
			{ AssetId = "Struct_TimberColumnLotus", Offset = { -6.2, 0, -5.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Struct_TimberColumnLotus", Offset = { -6.2, 0, 5.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Struct_TimberColumnLotus", Offset = { 6.2, 0, -5.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Struct_TimberColumnLotus", Offset = { 6.2, 0, 5.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { -34.5, 0, -28.5 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { -34.5, 0, 28.5 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { 34.5, 0, -28.5 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Arch_ImperialColumn", Offset = { 34.5, 0, 28.5 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Floor_InlayMat_10", Offset = { -14.0, 0.04, -10.1 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Floor_InlayMat_10", Offset = { 0.0, 0.04, -10.1 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Floor_InlayMat_10", Offset = { 14.0, 0.04, -10.1 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Carpet_HallRunner", Offset = { -22.0, 0.05, 0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Carpet_HallRunner", Offset = { 0.0, 0.05, 0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Screen_GeduanLow_8", Offset = { -14.0, 0, -5.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Screen_GeduanLow_8", Offset = { 0.0, 0, -5.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Screen_GeduanLow_8", Offset = { 14.0, 0, -5.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Shelf_Bogujia_7", Offset = { -7.0, 0, -10.1 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Shelf_Bogujia_7", Offset = { 7.0, 0, -10.1 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Light_WallLanternSconce", Offset = { -34.2, 6.5, -7.5 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Light_WallLanternSconce", Offset = { -34.2, 6.5, 7.5 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Light_ImperialChandelier", Offset = { 0.0, 9.6, 0.0 }, YawDeg = 0, PlotRelative = true },
			-- Unified Level 1 Cashier Counter + Collect Cash stack anchor
			{ AssetId = "Station_TimberCashierDesk", Offset = { -28.0, 0, -10.0 }, YawDeg = 180, PlotRelative = true },
			{ AssetId = "Prop_CashStackBundle", Offset = { -28.0, 3.6, -15.7 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Prop_RollingCart", Offset = { 21.0, 0, -3.5 }, YawDeg = 15, PlotRelative = true },
			{ AssetId = "Prop_SupplyCrate_Std", Offset = { 32.0, 0, -2.5 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{
		Id = "z1a_table_ts2",
		Order = 2,
		Zone = "Zone1A",
		DisplayName = "Hall Table TS2",
		Kind = "Table",
		Cost = 25,
		PrerequisitePad = "z1a_starter_hall",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_CarvedTimber4Seat_v2",
		LocalOffset = { -1.8, 0.5, -18.6 },
		TableAnchor = { 0.0, 0.0, -10.1 },
		ModularPieces = tableAt(0.0, 0.0, -10.1, "Table_CarvedTimber4Seat_v2", "Seat_StarterStool", 4, 3.6, "Pot_01_Single_v2", 1.0, 3.01, {
			{ AssetId = "Prop_CondimentSet", Offset = { 1.6, 3.01, -8.5 }, YawDeg = 0, PlotRelative = true },
		}),
	},
	{
		Id = "z1a_kitchen_pass",
		Order = 3,
		Zone = "Zone1A",
		DisplayName = "Open Kitchen Pass",
		Kind = "Structure",
		Cost = 75,
		PrerequisitePad = "z1a_table_ts2",
		ModelAsset = "Station_OpenKitchenPass",
		LocalOffset = { 23.6, 0.5, 9.0 },
		ModularPieces = {
			{ AssetId = "Station_OpenKitchenPass", Offset = { 30.5, 0, 8.5 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Decor_WineJarStack", Offset = { 32.5, 0, 15.0 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{
		Id = "z1a_table_ts1",
		Order = 4,
		Zone = "Zone1A",
		DisplayName = "Hall Table TS1",
		Kind = "Table",
		Cost = 180,
		PrerequisitePad = "z1a_kitchen_pass",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_CarvedTimber4Seat_v2",
		LocalOffset = { -14.0, 0.5, -18.6 },
		TableAnchor = { -14.0, 0.0, -10.1 },
		ModularPieces = tableAt(-14.0, 0.0, -10.1, "Table_CarvedTimber4Seat_v2", "Seat_StarterStool", 4, 3.6, "Pot_01_Single_v2", 1.0, 3.01, {
			{ AssetId = "Prop_CondimentSet", Offset = { -12.4, 3.01, -11.7 }, YawDeg = 90, PlotRelative = true },
		}),
	},
	{
		Id = "z1b_intake_conveyor",
		Order = 5,
		Zone = "Zone1A",
		DisplayName = "AFK Intake Conveyor Belt",
		Kind = "Feature",
		Cost = 450,
		PrerequisitePad = "z1a_table_ts1",
		ModelAsset = "Station_IntakeConveyor",
		LocalOffset = { 20.0, 0.5, 0.0 },
		ModularPieces = {
			{ AssetId = "Station_IntakeConveyor", Offset = { 29.5, 0, 0.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Prop_SupplyCrate_Std", Offset = { 31.8, 2.8, 0.0 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Prop_SupplyCrate_Gold2x", Offset = { 27.2, 2.8, 0.0 }, YawDeg = 12, PlotRelative = true },
		},
	},
	{
		Id = "z1a_booth_bs2",
		Order = 6,
		Zone = "Zone1A",
		DisplayName = "Velvet Booth BS2",
		Kind = "Table",
		Cost = 900,
		PrerequisitePad = "z1b_intake_conveyor",
		RoomType = "Booth",
		SeatsAdded = 4,
		ModelAsset = "Table_BoothTimberRect_v2",
		LocalOffset = { -8.0, 0.5, -18.6 },
		TableAnchor = { -6.0, 0.0, -25.6 },
		ModularPieces = boothAt(-6.0, -25.6, 180, "Pot_02_YinYang_v2"),
	},
	{
		Id = "z1a_supplier_dock",
		Order = 7,
		Zone = "Zone1A",
		DisplayName = "Supplier Dock & Racks",
		Kind = "Feature",
		Cost = 1500,
		PrerequisitePad = "z1a_booth_bs2",
		ModelAsset = "Prop_IngredientRack_3Tier",
		LocalOffset = { 30.0, 0.5, -5.8 },
		ModularPieces = {
			{ AssetId = "Prop_IngredientRack_3Tier", Offset = { -12.0, 0, -23.8 }, YawDeg = 180, PlotRelative = true },
			{ AssetId = "Prop_IngredientRack_3Tier", Offset = { 0.0, 0, -23.8 }, YawDeg = 180, PlotRelative = true },
			{ AssetId = "Prop_IngredientRack_3Tier", Offset = { 12.0, 0, -23.8 }, YawDeg = 180, PlotRelative = true },
		},
	},
	{
		Id = "z1a_table_ts3",
		Order = 8,
		Zone = "Zone1A",
		DisplayName = "Hall Table TS3",
		Kind = "Table",
		Cost = 2500,
		PrerequisitePad = "z1a_supplier_dock",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_CarvedTimber4Seat_v2",
		LocalOffset = { 14.0, 0.5, -18.6 },
		TableAnchor = { 14.0, 0.0, -10.1 },
		ModularPieces = tableAt(14.0, 0.0, -10.1, "Table_CarvedTimber4Seat_v2", "Seat_LacquerDiningChair", 4, 3.7, "Pot_02_YinYang_v2", 1.0, 3.01, {
			{ AssetId = "Prop_CondimentSet", Offset = { 12.4, 3.01, -8.5 }, YawDeg = 180, PlotRelative = true },
		}),
	},
	{
		Id = "z1b_diy_sauce_bar",
		Order = 9,
		Zone = "Zone1A",
		DisplayName = "DIY Sauce Pavilion",
		Kind = "Feature",
		Cost = 4200,
		PrerequisitePad = "z1a_table_ts3",
		ModelAsset = "Station_DIYSaucePavilion",
		LocalOffset = { 22.8, 0.5, 20.7 },
		ModularPieces = {
			{ AssetId = "Station_DIYSaucePavilion", Offset = { 24.5, 0, 26.6 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Prop_CondimentSet", Offset = { 22.5, 3.5, 26.6 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{
		Id = "z1a_booth_bs1",
		Order = 10,
		Zone = "Zone1A",
		DisplayName = "Velvet Booth BS1",
		Kind = "Table",
		Cost = 7000,
		PrerequisitePad = "z1b_diy_sauce_bar",
		RoomType = "Booth",
		SeatsAdded = 4,
		ModelAsset = "Table_BoothTimberRect_v2",
		LocalOffset = { -20.0, 0.5, -18.6 },
		TableAnchor = { -18.0, 0.0, -25.6 },
		ModularPieces = boothAt(-18.0, -25.6, 180, "Pot_02_YinYang_v2"),
	},
	{
		Id = "z1a_staff_station",
		Order = 11,
		Zone = "Zone1A",
		DisplayName = "Staff Dispatch Desk",
		Kind = "Feature",
		Cost = 11500,
		PrerequisitePad = "z1a_booth_bs1",
		ModelAsset = "Station_RobotChargingDock",
		LocalOffset = { 23.0, 0.5, -9.6 },
		ModularPieces = {
			{ AssetId = "Cabinet_Beicantai", Offset = { 23.0, 0, -11.8 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Decor_CalligraphyScrollPair", Offset = { 23.0, 4.5, -12.6 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{
		Id = "z1b_unlock",
		Order = 12,
		Zone = "Zone1B",
		DisplayName = "Booth BS3 & Expand North Hall",
		Kind = "Table",
		Cost = 42000,
		PrerequisitePad = "z1a_staff_station",
		RoomType = "Booth",
		SeatsAdded = 4,
		ModelAsset = "Table_BoothTimberRect_v2",
		LocalOffset = { 5.0, 0.5, -18.6 },
		TableAnchor = { 6.0, 0.0, -25.6 },
		ModularPieces = {
			-- North Hall expansion dividers & lighting
			{ AssetId = "Screen_GeduanLow_8", Offset = { -12.0, 0, 5.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Screen_GeduanLow_8", Offset = { 12.0, 0, 5.2 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Screen_GeduanLow_8", Offset = { -20.2, 0, 16.6 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Screen_GeduanLow_8", Offset = { -20.2, 0, 24.6 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Floor_InlayMat_10", Offset = { -12.0, 0.04, 10.1 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Floor_InlayMat_10", Offset = { 12.0, 0.04, 10.1 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Light_ImperialChandelier", Offset = { -12.0, 9.6, 10.1 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Light_ImperialChandelier", Offset = { 12.0, 9.6, 10.1 }, YawDeg = 0, PlotRelative = true },
			-- Booth BS3 assembly
			{ AssetId = "Table_BoothTimberRect_v2", Offset = { 6.0, 0, -25.6 }, YawDeg = 180, PlotRelative = true },
			{ AssetId = "Pot_03_QuadGrid_v2", Offset = { 6.0, 3.01, -25.6 }, YawDeg = 180, PlotRelative = true, Scale = { 1.0, 1.0, 1.0 } },
			{ AssetId = "Seat_RedVelvetBoothBench", Offset = { 6.0, 0, -22.5 }, YawDeg = 180, PlotRelative = true },
			{ AssetId = "Seat_RedVelvetBoothBench", Offset = { 6.0, 0, -28.7 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Struct_BoothArch", Offset = { 6.0, 0, -25.6 }, YawDeg = 180, PlotRelative = true },
		},
	},

	-- ==================== FLOOR 1 / ZONE 1B: NORTH HALL, LOUNGE & OPERA STAGE (Orders 13..22) ====================
	{
		Id = "z1b_waiting_bench",
		Order = 13,
		Zone = "Zone1B",
		DisplayName = "Waiting Lounge Bench",
		Kind = "Feature",
		Cost = 18000,
		PrerequisitePad = "z1b_unlock",
		ModelAsset = "Station_WaitingLoungeBench",
		LocalOffset = { -27.5, 0.5, 14.0 },
		ModularPieces = {
			{ AssetId = "Station_WaitingLoungeBench", Offset = { -33.0, 0, 15.0 }, YawDeg = 270, PlotRelative = true },
			{ AssetId = "Carpet_VIPRoundRug", Offset = { -28.5, 0.04, 15.0 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{
		Id = "z1b_table_tn1",
		Order = 14,
		Zone = "Zone1B",
		DisplayName = "North Table TN1",
		Kind = "Table",
		Cost = 28000,
		PrerequisitePad = "z1b_waiting_bench",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_CarvedTimber4Seat_v2",
		LocalOffset = { -11.0, 0.5, 18.6 },
		TableAnchor = { -12.0, 0.0, 10.1 },
		ModularPieces = tableAt(-12.0, 0.0, 10.1, "Table_CarvedTimber4Seat_v2", "Seat_LacquerDiningChair", 4, 3.7, "Pot_02_YinYang_v2", 1.0, 3.01, nil),
	},
	{
		Id = "z1b_snack_cart",
		Order = 15,
		Zone = "Zone1B",
		DisplayName = "Waiting Snack Cart",
		Kind = "Feature",
		Cost = 38000,
		PrerequisitePad = "z1b_table_tn1",
		ModelAsset = "Station_WaitingSnackCart",
		LocalOffset = { -24.2, 0.5, 8.0 },
		ModularPieces = {
			{ AssetId = "Station_WaitingSnackCart", Offset = { -30.5, 0, 8.0 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{
		Id = "z1b_table_tn2",
		Order = 16,
		Zone = "Zone1B",
		DisplayName = "North Table TN2",
		Kind = "Table",
		Cost = 68000,
		PrerequisitePad = "z1b_snack_cart",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_CarvedTimber4Seat_v2",
		LocalOffset = { 11.0, 0.5, 18.6 },
		TableAnchor = { 12.0, 0.0, 10.1 },
		ModularPieces = tableAt(12.0, 0.0, 10.1, "Table_CarvedTimber4Seat_v2", "Seat_LacquerDiningChair", 4, 3.7, "Pot_03_QuadGrid_v2", 1.0, 3.01, nil),
	},
	{
		Id = "z1b_delivery_robot",
		Order = 17,
		Zone = "Zone1B",
		DisplayName = "Delivery Robot Dock (+20% Speed)",
		Kind = "Feature",
		Cost = 120000,
		PrerequisitePad = "z1b_table_tn2",
		ModelAsset = "Station_RobotChargingDock",
		LocalOffset = { 28.3, 0.5, 18.8 },
		ModularPieces = {
			{ AssetId = "Station_RobotChargingDock", Offset = { 32.5, 0, 25.0 }, YawDeg = 90, PlotRelative = true },
			{ AssetId = "Prop_DeliveryRobot", Offset = { 28.6, 0, 25.0 }, YawDeg = 90, PlotRelative = true },
		},
	},
	{
		Id = "z1b_booth_bn1",
		Order = 18,
		Zone = "Zone1B",
		DisplayName = "Velvet Booth BN1",
		Kind = "Table",
		Cost = 200000,
		PrerequisitePad = "z1b_delivery_robot",
		RoomType = "Booth",
		SeatsAdded = 4,
		ModelAsset = "Table_BoothTimberRect_v2",
		LocalOffset = { -16.0, 0.5, 18.6 },
		TableAnchor = { -13.5, 0.0, 25.6 },
		ModularPieces = boothAt(-13.5, 25.6, 0, "Pot_03_QuadGrid_v2"),
	},
	{
		Id = "z1b_nail_salon",
		Order = 19,
		Zone = "Zone1B",
		DisplayName = "Nail Salon Alcove (+15% Tips)",
		Kind = "Feature",
		Cost = 320000,
		PrerequisitePad = "z1b_booth_bn1",
		ModelAsset = "Station_NailSalonAlcove",
		LocalOffset = { -27.7, 0.5, 20.5 },
		ModularPieces = {
			{ AssetId = "Station_NailSalonAlcove", Offset = { -28.0, 0, 26.8 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Seat_LacquerDiningChair", Offset = { -28.0, 0, 23.6 }, YawDeg = 180, PlotRelative = true },
		},
	},
	{
		Id = "z1b_booth_bn2",
		Order = 20,
		Zone = "Zone1B",
		DisplayName = "Velvet Booth BN2",
		Kind = "Table",
		Cost = 490000,
		PrerequisitePad = "z1b_nail_salon",
		RoomType = "Booth",
		SeatsAdded = 4,
		ModelAsset = "Table_BoothTimberRect_v2",
		LocalOffset = { 16.0, 0.5, 18.6 },
		TableAnchor = { 13.5, 0.0, 25.6 },
		ModularPieces = boothAt(13.5, 25.6, 0, "Pot_03_QuadGrid_v2"),
	},
	{
		Id = "z1b_bian_lian_stage",
		Order = 21,
		Zone = "Zone1B",
		DisplayName = "Sichuan Bian Lian Opera Stage",
		Kind = "Feature",
		Cost = 720000,
		PrerequisitePad = "z1b_booth_bn2",
		ModelAsset = "Station_BianLianOperaStage",
		LocalOffset = { 0.0, 0.5, 16.0 },
		ModularPieces = {
			{ AssetId = "Station_BianLianOperaStage", Offset = { 0.0, 0, 24.25 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Decor_OperaWallBanner", Offset = { -8.2, 2.4, 28.4 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Decor_OperaWallBanner", Offset = { 8.2, 2.4, 28.4 }, YawDeg = 0, PlotRelative = true },
		},
	},
	{
		Id = "z2_mezzanine_unlock",
		Order = 22,
		Zone = "Zone2",
		DisplayName = "Express Elevator & Floor 2 (Baojian)",
		Kind = "Structure",
		Cost = 4500000,
		PrerequisitePad = "z1b_bian_lian_stage",
		ModelAsset = "Elev_TimberGoldShaft",
		LocalOffset = { 27.0, 0.5, -14.5 },
		ModularPieces = {
			-- Fixed Gold Lantern Express Elevator at (30, y, -23.5) facing +Z (yaw 180)
			{ AssetId = "Elev_TimberGoldShaft", Offset = { 30.0, 0.0, -23.5 }, YawDeg = 180, PlotRelative = true },
			{ AssetId = "Elev_GoldLanternCab", Offset = { 30.0, 0.3, -23.5 }, YawDeg = 180, PlotRelative = true },
			{ AssetId = "Elev_SlidingDoors", Offset = { 30.0, 0.0, -19.6 }, YawDeg = 0, PlotRelative = true },
			{ AssetId = "Elev_SlidingDoors", Offset = { 30.0, 14.5, -19.6 }, YawDeg = 0, PlotRelative = true },
			-- Yu Garden Enclosed Level 2 Front Facade (5 x 12-stud bays along -X street edge)
			{ AssetId = "Wall_L2_PlasterBay_12", Offset = { -35.3, 14.5, -24 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Wall_L2_TimberWindow_12", Offset = { -35.3, 14.5, -12 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Balcony_L2Covered_12", Offset = { -37.2, 14.5, 0 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Wall_L2_TimberWindow_12", Offset = { -35.3, 14.5, 12 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Wall_L2_PlasterBay_12", Offset = { -35.3, 14.5, 24 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Prop_BlossomCluster", Offset = { -38.8, 17.5, 0 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Prop_LanternRow_12", Offset = { -36.8, 26.8, -24 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Prop_LanternRow_12", Offset = { -36.8, 26.8, 0 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Prop_LanternRow_12", Offset = { -36.8, 26.8, 24 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			-- Upturned Yu Garden corner eaves (verified yaw: 0 south, 90 north)
			{ AssetId = "Roof_CornerUpturn", Offset = { -36.5, 26.5, -29.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Roof_CornerUpturn", Offset = { -36.5, 26.5, 29.5 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			-- Service Pantry (PAN)
			{ AssetId = "Cabinet_Beicantai", Offset = { 33.5, 14.5, 17.0 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Light_ImperialChandelier", Offset = { 0.0, 23.6, 0.0 }, YawDeg = 0, PlotRelative = true, FloorNum = 2 },
		},
	},

	-- ==================== FLOOR 2 / ZONE 2: 4 ENCLOSED BAOJIAN (10.0 STUDS) + 2 WINDOW TABLES (Orders 23..34) ====================
	{
		Id = "z2_room_r1",
		Order = 23,
		Zone = "Zone2",
		DisplayName = "Private Baojian R1 (VIP 4x)",
		Kind = "Table",
		Cost = 1800000,
		PrerequisitePad = "z2_mezzanine_unlock",
		RoomType = "VIP",
		SeatsAdded = 6,
		ModelAsset = "Table_VIPRoundLacquer_v2",
		LocalOffset = { -14.5, 15.0, -2.4 },
		TableAnchor = { -13.6, 14.5, -19.0 },
		ModularPieces = baojianRoomPieces("R1", -13.6, -19.0, -21.5, 0.5, -6.7, true, 0),
	},
	{
		Id = "z2_window_w1",
		Order = 24,
		Zone = "Zone2",
		DisplayName = "Street Window Table W1",
		Kind = "Table",
		Cost = 2900000,
		PrerequisitePad = "z2_room_r1",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_CarvedTimber4Seat_v2",
		LocalOffset = { -28.0, 15.0, -13.0 },
		TableAnchor = { -28.0, 14.5, -23.0 },
		ModularPieces = tableAt(-28.0, 14.5, -23.0, "Table_CarvedTimber4Seat_v2", "Seat_LacquerDiningChair", 4, 3.7, "Pot_03_QuadGrid_v2", 1.0, 3.01, nil),
	},
	{
		Id = "z2_room_r3",
		Order = 25,
		Zone = "Zone2",
		DisplayName = "Private Baojian R3 (VIP 4x)",
		Kind = "Table",
		Cost = 4200000,
		PrerequisitePad = "z2_window_w1",
		RoomType = "VIP",
		SeatsAdded = 6,
		ModelAsset = "Table_VIPRoundLacquer_v2",
		LocalOffset = { -6.5, 15.0, 2.4 },
		TableAnchor = { -13.6, 14.5, 19.0 },
		ModularPieces = baojianRoomPieces("R3", -13.6, 19.0, -21.5, 0.5, 6.7, false, 180),
	},
	{
		Id = "z2_r1_deluxe",
		Order = 26,
		Zone = "Zone2",
		DisplayName = "R1 Tea & Sideboard Deluxe",
		Kind = "Feature",
		Cost = 22000000,
		PrerequisitePad = "z2_room_r3",
		ModelAsset = "Cabinet_Beicantai",
		LocalOffset = { -3.7, 15.0, -19.0 },
		ModularPieces = {
			{ AssetId = "Cabinet_Beicantai", Offset = { -13.6, 14.5, -27.7 }, YawDeg = 180, PlotRelative = true, CameraZone = "R1", FloorNum = 2 },
			{ AssetId = "Station_CourtyardTeaSet", Offset = { -17.0, 14.5, -9.8 }, YawDeg = 0, PlotRelative = true, CameraZone = "R1", FloorNum = 2 },
			{ AssetId = "Decor_CalligraphyScrollPair", Offset = { -13.6, 19.5, -28.2 }, YawDeg = 0, PlotRelative = true, CameraZone = "R1", FloorNum = 2 },
		},
	},
	{
		Id = "z2_room_r2",
		Order = 27,
		Zone = "Zone2",
		DisplayName = "Private Baojian R2 (VIP 4x)",
		Kind = "Table",
		Cost = 70000000,
		PrerequisitePad = "z2_r1_deluxe",
		RoomType = "VIP",
		SeatsAdded = 6,
		ModelAsset = "Table_VIPRoundLacquer_v2",
		LocalOffset = { 7.5, 15.0, -2.4 },
		TableAnchor = { 8.4, 14.5, -19.0 },
		ModularPieces = baojianRoomPieces("R2", 8.4, -19.0, 0.5, 22.5, -6.7, true, 0),
	},
	{
		Id = "z2_window_w2",
		Order = 28,
		Zone = "Zone2",
		DisplayName = "Street Window Table W2",
		Kind = "Table",
		Cost = 180000000,
		PrerequisitePad = "z2_room_r2",
		RoomType = "Normal",
		SeatsAdded = 4,
		ModelAsset = "Table_CarvedTimber4Seat_v2",
		LocalOffset = { -28.0, 15.0, 13.0 },
		TableAnchor = { -28.0, 14.5, 23.0 },
		ModularPieces = tableAt(-28.0, 14.5, 23.0, "Table_CarvedTimber4Seat_v2", "Seat_LacquerDiningChair", 4, 3.7, "Pot_03_QuadGrid_v2", 1.0, 3.01, nil),
	},
	{
		Id = "z2_r3_deluxe",
		Order = 29,
		Zone = "Zone2",
		DisplayName = "R3 Tea & Sideboard Deluxe",
		Kind = "Feature",
		Cost = 400000000,
		PrerequisitePad = "z2_window_w2",
		ModelAsset = "Cabinet_Beicantai",
		LocalOffset = { -3.7, 15.0, 19.0 },
		ModularPieces = {
			{ AssetId = "Cabinet_Beicantai", Offset = { -13.6, 14.5, 27.7 }, YawDeg = 0, PlotRelative = true, CameraZone = "R3", FloorNum = 2 },
			{ AssetId = "Station_CourtyardTeaSet", Offset = { -17.0, 14.5, 9.8 }, YawDeg = 0, PlotRelative = true, CameraZone = "R3", FloorNum = 2 },
			{ AssetId = "Decor_CalligraphyScrollPair", Offset = { -13.6, 19.5, 28.2 }, YawDeg = 180, PlotRelative = true, CameraZone = "R3", FloorNum = 2 },
		},
	},
	{
		Id = "z2_room_r4",
		Order = 30,
		Zone = "Zone2",
		DisplayName = "Private Baojian R4 (VIP 4x)",
		Kind = "Table",
		Cost = 800000000,
		PrerequisitePad = "z2_r3_deluxe",
		RoomType = "VIP",
		SeatsAdded = 6,
		ModelAsset = "Table_VIPRoundLacquer_v2",
		LocalOffset = { 15.5, 15.0, 2.4 },
		TableAnchor = { 8.4, 14.5, 19.0 },
		ModularPieces = baojianRoomPieces("R4", 8.4, 19.0, 0.5, 22.5, 6.7, false, 180),
	},
	{
		Id = "z2_r2_deluxe",
		Order = 31,
		Zone = "Zone2",
		DisplayName = "R2 Tea & Sideboard Deluxe",
		Kind = "Feature",
		Cost = 1500000000,
		PrerequisitePad = "z2_room_r4",
		ModelAsset = "Cabinet_Beicantai",
		LocalOffset = { 18.3, 15.0, -19.0 },
		ModularPieces = {
			{ AssetId = "Cabinet_Beicantai", Offset = { 8.4, 14.5, -27.7 }, YawDeg = 180, PlotRelative = true, CameraZone = "R2", FloorNum = 2 },
			{ AssetId = "Station_CourtyardTeaSet", Offset = { 5.0, 14.5, -9.8 }, YawDeg = 0, PlotRelative = true, CameraZone = "R2", FloorNum = 2 },
			{ AssetId = "Decor_CalligraphyScrollPair", Offset = { 8.4, 19.5, -28.2 }, YawDeg = 0, PlotRelative = true, CameraZone = "R2", FloorNum = 2 },
		},
	},
	{
		Id = "z2_r4_deluxe",
		Order = 32,
		Zone = "Zone2",
		DisplayName = "R4 Tea & Sideboard Deluxe",
		Kind = "Feature",
		Cost = 2600000000,
		PrerequisitePad = "z2_r2_deluxe",
		ModelAsset = "Cabinet_Beicantai",
		LocalOffset = { 18.3, 15.0, 19.0 },
		ModularPieces = {
			{ AssetId = "Cabinet_Beicantai", Offset = { 8.4, 14.5, 27.7 }, YawDeg = 0, PlotRelative = true, CameraZone = "R4", FloorNum = 2 },
			{ AssetId = "Station_CourtyardTeaSet", Offset = { 5.0, 14.5, 9.8 }, YawDeg = 0, PlotRelative = true, CameraZone = "R4", FloorNum = 2 },
			{ AssetId = "Decor_CalligraphyScrollPair", Offset = { 8.4, 19.5, 28.2 }, YawDeg = 180, PlotRelative = true, CameraZone = "R4", FloorNum = 2 },
		},
	},
	{
		Id = "z2_gallery_tea",
		Order = 33,
		Zone = "Zone2",
		DisplayName = "Gallery Tea Lounge",
		Kind = "Feature",
		Cost = 4200000000,
		PrerequisitePad = "z2_r4_deluxe",
		ModelAsset = "Station_CourtyardTeaSet",
		LocalOffset = { -25.9, 15.0, 0.0 },
		ModularPieces = {
			{ AssetId = "Station_CourtyardTeaSet", Offset = { -32.0, 14.5, 0.0 }, YawDeg = 90, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Decor_PotBamboo", Offset = { -32.0, 14.5, -5.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 2 },
			{ AssetId = "Decor_PotBamboo", Offset = { -32.0, 14.5, 5.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 2 },
		},
	},
	{
		Id = "z3_rooftop_unlock",
		Order = 34,
		Zone = "Zone3",
		DisplayName = "Build Level 3 Water Garden & Rooftop",
		Kind = "Structure",
		Cost = 18000000000,
		PrerequisitePad = "z2_gallery_tea",
		ModelAsset = "Garden_MoonGateWall",
		LocalOffset = { 29.5, 15.0, -13.0 },
		ModularPieces = {
			-- Floor 3 Elevator Doors matching fixed shaft (30, 28.5, -23.5)
			{ AssetId = "Elev_SlidingDoors", Offset = { 30.0, 28.5, -19.6 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			-- Level 3 front garden screen along -X street edge (replaces retired Giant Koi!)
			{ AssetId = "Wall_L3_FrontScreen_12", Offset = { -35.3, 28.5, -24 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Wall_L3_FrontScreen_12", Offset = { -35.3, 28.5, -12 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Wall_L3_FrontScreen_12", Offset = { -35.3, 28.5, 0 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Wall_L3_FrontScreen_12", Offset = { -35.3, 28.5, 12 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Wall_L3_FrontScreen_12", Offset = { -35.3, 28.5, 24 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
			-- Moon Gate Wall threshold separating veranda garden from Koi Moat bridge
			{ AssetId = "Garden_MoonGateWall", Offset = { -8.5, 28.5, 0.0 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
			-- Perimeter stone lanterns
			{ AssetId = "Garden_StoneLantern", Offset = { -4.6, 28.5, -27.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_StoneLantern", Offset = { 3.0, 28.5, -27.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_StoneLantern", Offset = { 33.8, 28.5, -12.0 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_StoneLantern", Offset = { 33.8, 28.5, 11.0 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
		},
	},

	-- ==================== FLOOR 3 / ZONE 3: 5 ALCOVES + WATER GARDEN + ENCLOSED SHUIXIE PAVILION (Orders 35..46) ====================
	{
		Id = "z3_alcove_a",
		Order = 35,
		Zone = "Zone3",
		DisplayName = "Veranda Alcove A (25x)",
		Kind = "Table",
		Cost = 6000000000,
		PrerequisitePad = "z3_rooftop_unlock",
		RoomType = "Rooftop",
		SeatsAdded = 4,
		ModelAsset = "Garden_VerandaAlcove",
		LocalOffset = { -27.5, 29.0, -12.8 },
		TableAnchor = { -27.5, 28.5, -22.5 },
		ModularPieces = alcoveAt(-27.5, -22.5, 180),
	},
	{
		Id = "z3_taihu_rockery",
		Order = 36,
		Zone = "Zone3",
		DisplayName = "Taihu Rockery & Maple",
		Kind = "Feature",
		Cost = 10000000000,
		PrerequisitePad = "z3_alcove_a",
		ModelAsset = "Garden_TaihuRockery_L",
		LocalOffset = { -28.0, 29.0, -8.0 },
		ModularPieces = {
			{ AssetId = "Garden_TaihuRockery_L", Offset = { -29.0, 28.5, 0.0 }, YawDeg = 270, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_MossRockBed", Offset = { -29.0, 28.5, 4.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_MapleTree", Offset = { -28.0, 28.5, -10.5 }, YawDeg = 18, PlotRelative = true, FloorNum = 3 },
		},
	},
	{
		Id = "z3_alcove_c",
		Order = 37,
		Zone = "Zone3",
		DisplayName = "Veranda Alcove C (25x)",
		Kind = "Table",
		Cost = 15500000000,
		PrerequisitePad = "z3_taihu_rockery",
		RoomType = "Rooftop",
		SeatsAdded = 4,
		ModelAsset = "Garden_VerandaAlcove",
		LocalOffset = { -27.5, 29.0, 12.8 },
		TableAnchor = { -27.5, 28.5, 22.5 },
		ModularPieces = alcoveAt(-27.5, 22.5, 0),
	},
	{
		Id = "z3_bamboo_walk",
		Order = 38,
		Zone = "Zone3",
		DisplayName = "Bamboo Walk & Lanterns",
		Kind = "Feature",
		Cost = 110000000000,
		PrerequisitePad = "z3_alcove_c",
		ModelAsset = "Garden_BambooClump",
		LocalOffset = { 12.0, 29.0, -21.0 },
		ModularPieces = {
			{ AssetId = "Garden_BambooClump", Offset = { 7.0, 28.5, -27.0 }, YawDeg = 180, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_BambooClump", Offset = { 12.0, 28.5, -27.0 }, YawDeg = 175, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_BambooClump", Offset = { 17.0, 28.5, -27.0 }, YawDeg = 185, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_StoneLantern", Offset = { 21.0, 28.5, -16.4 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
		},
	},
	{
		Id = "z3_alcove_b",
		Order = 39,
		Zone = "Zone3",
		DisplayName = "Veranda Alcove B (25x)",
		Kind = "Table",
		Cost = 290000000000,
		PrerequisitePad = "z3_bamboo_walk",
		RoomType = "Rooftop",
		SeatsAdded = 4,
		ModelAsset = "Garden_VerandaAlcove",
		LocalOffset = { -13.5, 29.0, -12.8 },
		TableAnchor = { -13.5, 28.5, -22.5 },
		ModularPieces = alcoveAt(-13.5, -22.5, 180),
	},
	{
		Id = "z3_garden_tea",
		Order = 40,
		Zone = "Zone3",
		DisplayName = "Courtyard Tea Set",
		Kind = "Feature",
		Cost = 620000000000,
		PrerequisitePad = "z3_alcove_b",
		ModelAsset = "Station_CourtyardTeaSet",
		LocalOffset = { -21.0, 29.0, 7.0 },
		ModularPieces = {
			{ AssetId = "Station_CourtyardTeaSet", Offset = { -19.0, 28.5, 0.0 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
		},
	},
	{
		Id = "z3_alcove_d",
		Order = 41,
		Zone = "Zone3",
		DisplayName = "Veranda Alcove D (25x)",
		Kind = "Table",
		Cost = 1150000000000,
		PrerequisitePad = "z3_garden_tea",
		RoomType = "Rooftop",
		SeatsAdded = 4,
		ModelAsset = "Garden_VerandaAlcove",
		LocalOffset = { -13.5, 29.0, 12.8 },
		TableAnchor = { -13.5, 28.5, 22.5 },
		ModularPieces = alcoveAt(-13.5, 22.5, 0),
	},
	{
		Id = "z3_koi_moat",
		Order = 42,
		Zone = "Zone3",
		DisplayName = "Koi & Lotus Moat Surround",
		Kind = "Feature",
		Cost = 1950000000000,
		PrerequisitePad = "z3_alcove_d",
		ModelAsset = "Pond_LotusKoiCluster",
		LocalOffset = { -3.6, 29.0, -19.0 },
		ModularPieces = {
			-- Stone pond curbs framing moat surrounding Water Pavilion
			{ AssetId = "Pond_CurbCorner", Offset = { -3.0, 28.5, -14.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbCorner", Offset = { 32.5, 28.5, -14.5 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbCorner", Offset = { 32.5, 28.5, 14.5 }, YawDeg = 180, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbCorner", Offset = { -3.0, 28.5, 14.5 }, YawDeg = 270, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbStraight_8", Offset = { 5.0, 28.5, -14.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbStraight_8", Offset = { 13.0, 28.5, -14.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbStraight_8", Offset = { 21.0, 28.5, -14.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbStraight_8", Offset = { 5.0, 28.5, 14.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbStraight_8", Offset = { 13.0, 28.5, 14.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbStraight_8", Offset = { 21.0, 28.5, 14.5 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbStraight_8", Offset = { 32.5, 28.5, -6.0 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_CurbStraight_8", Offset = { 32.5, 28.5, 6.0 }, YawDeg = 90, PlotRelative = true, FloorNum = 3 },
			-- Lotus & Koi 3D clusters resting in moat
			{ AssetId = "Pond_LotusKoiCluster", Offset = { 1.0, 28.65, -8.5 }, YawDeg = 15, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_LotusKoiCluster", Offset = { 1.0, 28.65, 8.5 }, YawDeg = 110, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_LotusKoiCluster", Offset = { 16.0, 28.65, -12.8 }, YawDeg = 40, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Pond_LotusKoiCluster", Offset = { 16.0, 28.65, 12.8 }, YawDeg = 220, PlotRelative = true, FloorNum = 3 },
		},
	},
	{
		Id = "z3_alcove_e",
		Order = 43,
		Zone = "Zone3",
		DisplayName = "Veranda Alcove E (25x)",
		Kind = "Table",
		Cost = 3100000000000,
		PrerequisitePad = "z3_koi_moat",
		RoomType = "Rooftop",
		SeatsAdded = 4,
		ModelAsset = "Garden_VerandaAlcove",
		LocalOffset = { 18.4, 29.0, 21.7 },
		TableAnchor = { 28.3, 28.5, 22.25 },
		ModularPieces = alcoveAt(28.3, 22.25, 90),
	},
	{
		Id = "z3_cascade_basin",
		Order = 44,
		Zone = "Zone3",
		DisplayName = "Stone Basin Cascade",
		Kind = "Feature",
		Cost = 4700000000000,
		PrerequisitePad = "z3_alcove_e",
		ModelAsset = "Garden_StoneBasinCascade",
		LocalOffset = { 8.0, 29.0, 20.0 },
		ModularPieces = {
			{ AssetId = "Garden_StoneBasinCascade", Offset = { 8.0, 28.5, 27.0 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_StoneLantern", Offset = { 18.0, 28.5, 16.2 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
			{ AssetId = "Garden_MapleTree", Offset = { -1.0, 28.5, 25.5 }, YawDeg = -22, PlotRelative = true, FloorNum = 3 },
		},
	},
	{
		Id = "z3_arched_bridge",
		Order = 45,
		Zone = "Zone3",
		DisplayName = "Arched Koi Bridge",
		Kind = "Feature",
		Cost = 7000000000000,
		PrerequisitePad = "z3_cascade_basin",
		ModelAsset = "Roof_ArchedKoiBridge_v2",
		LocalOffset = { -13.0, 29.0, 0.0 },
		ModularPieces = {
			{ AssetId = "Roof_ArchedKoiBridge_v2", Offset = { -0.25, 28.5, 0.0 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
		},
	},
	{
		Id = "z3_presidential_suite",
		Order = 46,
		Zone = "Zone3",
		DisplayName = "Presidential Water Pavilion (60x)",
		Kind = "Table",
		Cost = 12500000000000,
		PrerequisitePad = "z3_arched_bridge",
		RoomType = "Presidential",
		SeatsAdded = 8,
		ModelAsset = "Pav_RoofDoubleEave",
		LocalOffset = { -7.0, 29.0, 11.0 },
		TableAnchor = { 17.0, 29.7, 0.0 },
		ModularPieces = tableAt(
			17.0, 29.7, 0.0,
			"Table_LazySusanBanquet_v2",
			"Seat_BanquetDragonChair", 8, 7.1,
			"Pot_05_RoyalDragonBanquet_v2", 1.73, 3.41,
			{
				-- Raised Stone Plinth + Enclosed 10.0-stud Shuixie Pavilion Walls + Double-Eave Roof
				{ AssetId = "Pav_Plinth", Offset = { 17.0, 28.5, 0.0 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
				{ AssetId = "Pav_RoofDoubleEave", Offset = { 17.0, 39.7, 0.0 }, YawDeg = 0, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3 },
				-- West entry facade with animated double doors
				{ AssetId = "Pav_Wall_7", Offset = { 5.0, 29.7, -7.5 }, YawDeg = 90, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { -1, 0 }, CreateCollider = true },
				{ AssetId = "Pav_DoorSet_8", Offset = { 5.0, 29.7, 0.0 }, YawDeg = 90, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { -1, 0 }, AnimatedRole = "PavDoor" },
				{ AssetId = "Pav_Wall_7", Offset = { 5.0, 29.7, 7.5 }, YawDeg = 90, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { -1, 0 }, CreateCollider = true },
				-- East rear wall with Moon Window
				{ AssetId = "Pav_Wall_7", Offset = { 29.0, 29.7, -7.5 }, YawDeg = 90, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { 1, 0 }, CreateCollider = true },
				{ AssetId = "Pav_MoonWindow_8", Offset = { 29.0, 29.7, 0.0 }, YawDeg = 90, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { 1, 0 }, CreateCollider = true },
				{ AssetId = "Pav_Wall_7", Offset = { 29.0, 29.7, 7.5 }, YawDeg = 90, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { 1, 0 }, CreateCollider = true },
				-- South & North side walls with Moon Windows
				{ AssetId = "Pav_Wall_12", Offset = { 11.0, 29.7, -11.0 }, YawDeg = 0, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { 0, -1 }, CreateCollider = true },
				{ AssetId = "Pav_Wall_12", Offset = { 23.0, 29.7, -11.0 }, YawDeg = 0, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { 0, -1 }, CreateCollider = true },
				{ AssetId = "Pav_Wall_12", Offset = { 11.0, 29.7, 11.0 }, YawDeg = 0, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { 0, 1 }, CreateCollider = true },
				{ AssetId = "Pav_Wall_12", Offset = { 23.0, 29.7, 11.0 }, YawDeg = 0, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3, WallNormal = { 0, 1 }, CreateCollider = true },
				-- Compacted sideboards inside Pavilion (v2.2 render fix: sx=0.55 at Z = +-7.2!)
				{ AssetId = "Cabinet_Beicantai", Offset = { 27.6, 29.7, -7.2 }, YawDeg = 90, PlotRelative = true, Scale = { 0.55, 1.0, 1.0 }, FloorNum = 3 },
				{ AssetId = "Cabinet_Beicantai", Offset = { 27.6, 29.7, 7.2 }, YawDeg = 90, PlotRelative = true, Scale = { 0.55, 1.0, 1.0 }, FloorNum = 3 },
				{ AssetId = "Carpet_BanquetDragonRug", Offset = { 17.0, 29.73, 0.0 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
				{ AssetId = "Dish_ImperialDragonTower", Offset = { 20.5, 33.11, 0.0 }, YawDeg = 0, PlotRelative = true, FloorNum = 3 },
				{ AssetId = "Dish_KingCrabPlatter", Offset = { 13.5, 33.11, 0.0 }, YawDeg = 180, PlotRelative = true, FloorNum = 3 },
				{ AssetId = "Light_ImperialChandelier", Offset = { 17.0, 35.8, 0.0 }, YawDeg = 0, PlotRelative = true, CameraZone = "Pavilion", FloorNum = 3 },
			}
		),
	},

	-- ==================== REPEATABLE CHECKPOINT SPAWNER PADS (TRAP 1 Compliant, Gold Glowing) ====================
	-- Zone 1A (Lv 1 Suppliers & Lv 1 Staff)
	{ Id = "z1a_hire_supplier_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Walker Supplier", Kind = "SupplierSpawner", Cost = 45, PrerequisitePad = "z1a_starter_hall", SpawnerTier = 1, Repeatable = true, LocalOffset = { 30.0, 0.5, -11.5 } },
	{ Id = "z1a_hire_cook_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Prep Apprentice", Kind = "StaffSpawner", Cost = 65, PrerequisitePad = "z1a_table_ts2", SpawnerTier = 1, StaffRole = "Cook", Repeatable = true, LocalOffset = { 23.6, 0.5, 15.0 } },
	{ Id = "z1a_hire_server_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Rookie Server", Kind = "StaffSpawner", Cost = 65, PrerequisitePad = "z1a_table_ts2", SpawnerTier = 1, StaffRole = "Server", Repeatable = true, LocalOffset = { 17.5, 0.5, 15.0 } },
	{ Id = "z1a_hire_manager_lv1", Zone = "Zone1A", DisplayName = "Hire Lv 1 Shift Host", Kind = "StaffSpawner", Cost = 65, PrerequisitePad = "z1a_table_ts1", SpawnerTier = 1, StaffRole = "Manager", Repeatable = true, LocalOffset = { -28.0, 0.5, -22.5 } },

	-- Zone 1B (Lv 4 Supplier Checkpoint + Lv 1 Performer)
	{ Id = "z1b_hire_supplier_lv4", Zone = "Zone1B", DisplayName = "Checkpoint: Hire Lv 4 Small Truck", Kind = "SupplierSpawner", Cost = 12000, PrerequisitePad = "z1b_intake_conveyor", SpawnerTier = 4, Repeatable = true, LocalOffset = { 24.0, 0.5, -4.2 } },
	{ Id = "z1b_hire_performer_lv1", Zone = "Zone1B", DisplayName = "Hire Lv 1 Noodle Boy Performer", Kind = "StaffSpawner", Cost = 65, PrerequisitePad = "z1b_bian_lian_stage", SpawnerTier = 1, StaffRole = "Performer", Repeatable = true, LocalOffset = { 6.5, 0.5, 16.0 } },

	-- Zone 2 (Lv 8 River Boat Supplier + Lv 4 Staff Checkpoints)
	{ Id = "z2_hire_supplier_lv8", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 8 River Boat", Kind = "SupplierSpawner", Cost = 12000000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 8, Repeatable = true, LocalOffset = { 28.5, 15.0, -7.5 } },
	{ Id = "z2_hire_cook_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Broth Chef", Kind = "StaffSpawner", Cost = 42000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Cook", Repeatable = true, LocalOffset = { 28.5, 15.0, 0.0 } },
	{ Id = "z2_hire_server_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Expert Server", Kind = "StaffSpawner", Cost = 42000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Server", Repeatable = true, LocalOffset = { 28.5, 15.0, 6.0 } },
	{ Id = "z2_hire_manager_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Floor Manager", Kind = "StaffSpawner", Cost = 42000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Manager", Repeatable = true, LocalOffset = { 28.5, 15.0, 12.0 } },
	{ Id = "z2_hire_performer_lv4", Zone = "Zone2", DisplayName = "Checkpoint: Hire Lv 4 Noodle Dancer", Kind = "StaffSpawner", Cost = 42000, PrerequisitePad = "z2_mezzanine_unlock", SpawnerTier = 4, StaffRole = "Performer", Repeatable = true, LocalOffset = { 28.5, 15.0, 18.0 } },

	-- Zone 3 (Lv 11 Cargo Prop Plane + Lv 7 Staff Checkpoints)
	{ Id = "z3_hire_supplier_lv11", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 11 Cargo Prop Plane", Kind = "SupplierSpawner", Cost = 16000000000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 11, Repeatable = true, LocalOffset = { 28.0, 29.0, -17.5 } },
	{ Id = "z3_hire_cook_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 Head Chef", Kind = "StaffSpawner", Cost = 55000000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Cook", Repeatable = true, LocalOffset = { 21.5, 29.0, -23.0 } },
	{ Id = "z3_hire_server_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 Master Server", Kind = "StaffSpawner", Cost = 55000000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Server", Repeatable = true, LocalOffset = { 16.0, 29.0, -23.0 } },
	{ Id = "z3_hire_manager_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 General Manager", Kind = "StaffSpawner", Cost = 55000000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Manager", Repeatable = true, LocalOffset = { -1.5, 29.0, -23.0 } },
	{ Id = "z3_hire_performer_lv7", Zone = "Zone3", DisplayName = "Checkpoint: Hire Lv 7 Bian Lian Master", Kind = "StaffSpawner", Cost = 55000000, PrerequisitePad = "z3_rooftop_unlock", SpawnerTier = 7, StaffRole = "Performer", Repeatable = true, LocalOffset = { -7.0, 29.0, -23.0 } },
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

-- Helper returning plot-relative table center (TableAnchor if pad sits in aisle, else LocalOffset)
function PadConfig.GetTableAnchor(pad: PadSpec): { number }
	if pad.TableAnchor then
		return pad.TableAnchor
	end
	local fy = if pad.LocalOffset[2] >= 25 then 28.5 elseif pad.LocalOffset[2] >= 12 then 14.5 else 0.0
	return { pad.LocalOffset[1], fy, pad.LocalOffset[3] }
end

return PadConfig
