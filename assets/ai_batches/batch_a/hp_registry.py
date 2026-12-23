"""Asset list: id, target size in studs (W, D, H), builder, render view (azimuth, elevation)."""
from assets_floor import (carpet_hall_runner, carpet_vip_round, carpet_dragon,
                          screen_privacy, screen_lattice)
from assets_struct import (elev_shaft, elev_doors, elev_cab, wall_solid, wall_window,
                           wall_moongate, mezz_railing, imperial_column, grand_staircase)
from assets_decor import (chandelier, sconce, neon_sign, opera_banner, fu_lion,
                          koi_pond, koi_bridge, pagoda_gazebo)

ASSETS = [
    ("Carpet_HallRunner", (6.0, 14.0, 0.15), carpet_hall_runner, (32, 52)),
    ("Carpet_VIPRoundRug", (10.0, 10.0, 0.15), carpet_vip_round, (20, 58)),
    ("Carpet_BanquetDragonRug", (15.5, 15.5, 0.18), carpet_dragon, (15, 62)),
    ("Screen_CarvedPrivacyShield", (8.4, 1.2, 6.8), screen_privacy, (22, 18)),
    ("Screen_FrostedLatticeDivider", (7.5, 0.9, 6.5), screen_lattice, (28, 16)),
    ("Elev_ShaftTower", (7.5, 7.5, 29.0), elev_shaft, (30, 16)),
    ("Elev_SlidingDoors", (5.2, 0.8, 7.6), elev_doors, (24, 12)),
    ("Elev_GoldLanternCab", (6.4, 6.4, 9.5), elev_cab, (30, 5)),
    ("Arch_WallSolidPanel", (12.0, 1.0, 13.5), wall_solid, (24, 14)),
    ("Arch_WallWindowPanel", (12.0, 1.0, 13.5), wall_window, (24, 14)),
    ("Arch_WallMoonGateArch", (12.0, 1.4, 13.5), wall_moongate, (24, 14)),
    ("Arch_MezzanineRailing", (10.0, 0.8, 3.4), mezz_railing, (26, 22)),
    ("Arch_ImperialColumn", (2.0, 2.0, 13.5), imperial_column, (30, 16)),
    # H is left free: a true 14-stud rise plus banisters is taller than 14
    ("Arch_GrandStaircase", (7.0, 16.0, None), grand_staircase, (48, 26)),
    ("Light_ImperialChandelier", (5.8, 5.8, 4.6), chandelier, (20, 14)),
    ("Light_WallLanternSconce", (1.8, 2.2, 3.2), sconce, (52, 14)),
    ("Decor_NeonStorefrontSign", (14.0, 1.4, 4.2), neon_sign, (20, 14)),
    ("Decor_OperaWallBanner", (3.2, 0.4, 7.5), opera_banner, (22, 8)),
    ("Decor_GuardianFuLion", (3.0, 4.2, 4.8), fu_lion, (36, 16)),
    ("Roof_KoiPondBasin", (14.0, 10.0, 1.8), koi_pond, (24, 44)),
    ("Roof_ArchedKoiBridge", (12.0, 4.2, 3.6), koi_bridge, (28, 24)),
    ("Roof_PagodaGazebo", (13.5, 13.5, 11.5), pagoda_gazebo, (32, 18)),
]
