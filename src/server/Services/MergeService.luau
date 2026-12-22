--!strict
-- Pure Server-Authoritative Automatic 5-to-1 Cascading Merge Engine (ZERO Merge UI!)
-- Whenever a player owns >= 5 identical Suppliers or Staff (role + tier), automatically cascades 5 -> 1
-- into the next tier, emits MergeEventPayload for in-world golden swirl VFX + top-center toast.

local MergeService = {}

local MERGE_RATIO = 5

export type MergeResult = {
	Category: "Supplier" | "Staff",
	Role: string?,
	FromTier: number,
	ToTier: number,
	UnitName: string,
	CascadeDepth: number,
}

-- Pure testable cascading merge function (works identically in Roblox Server & Lune unit tests)
function MergeService.ApplyCascadingMerge(
	inventory: { [number]: number },
	maxTier: number,
	category: "Supplier" | "Staff",
	role: string?,
	getNameFn: (number) -> string
): { MergeResult }
	local events: { MergeResult } = {}
	local depth = 0
	local tier = 1

	while tier < maxTier do
		local count = inventory[tier] or 0
		if count >= MERGE_RATIO then
			local merges = math.floor(count / MERGE_RATIO)
			inventory[tier] = count - (merges * MERGE_RATIO)
			local nextTier = tier + 1
			inventory[nextTier] = (inventory[nextTier] or 0) + merges
			depth += 1

			table.insert(events, {
				Category = category,
				Role = role,
				FromTier = tier,
				ToTier = nextTier,
				UnitName = getNameFn(nextTier),
				CascadeDepth = depth,
			})
			-- Continue scanning upward so 25x Lv1 cascades cleanly -> 5x Lv2 -> 1x Lv3 in one atomic step!
		end
		tier += 1
	end

	return events
end

function MergeService.AddSupplierAndAutoMerge(
	suppliers: { [number]: number },
	tier: number,
	amount: number,
	supplierConfig: any
): { MergeResult }
	local clampedTier = math.clamp(math.floor(tier), 1, supplierConfig.MAX_TIER)
	suppliers[clampedTier] = (suppliers[clampedTier] or 0) + math.max(1, math.floor(amount))
	return MergeService.ApplyCascadingMerge(
		suppliers,
		supplierConfig.MAX_TIER,
		"Supplier",
		nil,
		function(t: number)
			return supplierConfig.Tiers[t].Name
		end
	)
end

function MergeService.AddStaffAndAutoMerge(
	staffInventory: { [string]: { [number]: number } },
	role: string,
	tier: number,
	amount: number,
	staffConfig: any
): { MergeResult }
	if not staffInventory[role] then
		staffInventory[role] = {}
	end
	local roleMap = staffInventory[role]
	local clampedTier = math.clamp(math.floor(tier), 1, staffConfig.MAX_TIER)
	roleMap[clampedTier] = (roleMap[clampedTier] or 0) + math.max(1, math.floor(amount))
	return MergeService.ApplyCascadingMerge(
		roleMap,
		staffConfig.MAX_TIER,
		"Staff",
		role,
		function(t: number)
			return staffConfig.GetRoleName(role, t)
		end
	)
end

return MergeService
