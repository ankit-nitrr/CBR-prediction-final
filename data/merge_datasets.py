"""
Dataset Harmonization & Merging Script.
Combines the existing experimental dataset (data/soil_cbr_dataset.csv, 149 samples
from Nagaraju et al., Buildings 2023) with the newly uploaded Indian Soil CBR Master
dataset (Indian_Soil_CBR_3000_Master.csv, 3,000 samples) into a unified master dataset
(data/combined_soil_cbr_dataset.csv) while keeping both original files intact.
"""

import os
import pandas as pd


USCS_TO_DOMAIN = {
    "CL": "CL (Lean Clay)",
    "CH": "CH (Fat Clay)",
    "ML": "ML (Silt)",
    "CL-ML": "CL-ML (Silty Clay)",
    "SC": "SC (Clayey Sand)",
    "SM": "SM (Silty Sand)",
    "SM-SC": "SM-SC (Silty Clayey Sand)",
    "SP": "SP (Poorly Graded Sand)",
    "SP-SM": "SP-SM (Poorly Graded Sand with Silt)",
    "SW-SM": "SW-SM (Well Graded Sand with Silt)",
    "SW": "SW (Well Graded Sand)",
    "GC": "GC (Clayey Gravel)",
    "GM": "GM (Silty Gravel)",
    "GM-GC": "GM-GC (Silty Clayey Gravel)",
    "GP": "GP (Poorly Graded Gravel)",
    "GP-GM": "GP-GM (Poorly Graded Gravel with Silt)",
    "GW": "GW (Well Graded Gravel)",
    "GW-GM": "GW-GM (Well Graded Gravel with Silt)",
}


def build_combined_dataset(
    existing_path: str = os.path.join("data", "soil_cbr_dataset.csv"),
    uploaded_path: str = "Indian_Soil_CBR_3000_Master.csv",
    output_path: str = os.path.join("data", "combined_soil_cbr_dataset.csv"),
) -> pd.DataFrame:
    """Loads, harmonizes, and combines the existing and uploaded CBR datasets."""
    if not os.path.exists(existing_path):
        raise FileNotFoundError(f"Existing dataset not found: {existing_path}")
    if not os.path.exists(uploaded_path):
        raise FileNotFoundError(f"Uploaded dataset not found: {uploaded_path}")

    df_real = pd.read_csv(existing_path).copy()
    df_real["is_experimental"] = 1

    df_syn_raw = pd.read_csv(uploaded_path)

    # For Non-Plastic (NP) soils, LL/PL/PI are physically 0.0 (matching df_real convention)
    # rather than missing lab measurements.
    ll = df_syn_raw["Liquid_Limit_pct"].fillna(0.0)
    pl = df_syn_raw["Plastic_Limit_pct"].fillna(0.0)
    pi = df_syn_raw["Plasticity_Index_pct"].fillna(0.0)

    soil_domain = df_syn_raw["USCS_Class"].map(
        lambda c: USCS_TO_DOMAIN.get(str(c).strip(), str(c).strip())
    )

    df_syn = pd.DataFrame(
        {
            "S_No": df_syn_raw["Sample_ID"].astype(str),
            "source_study": "Indian_Soil_CBR_3000_"
            + df_syn_raw["Region"].astype(str).str.replace(" ", "_", regex=False),
            "geographical_region": df_syn_raw["Region"].astype(str)
            + " ("
            + df_syn_raw["Representative_State"].astype(str)
            + ")",
            "test_condition": "Soaked "
            + df_syn_raw["Soaking_Duration_hours"].astype(str)
            + "-hr (IS 2720 Part 16, "
            + df_syn_raw["Compaction_Method"].astype(str)
            + ")",
            "soil_domain": soil_domain,
            "LL": ll,
            "PL": pl,
            "PI": pi,
            "fines_pct": df_syn_raw["Fines_pct"],
            "sand_pct": df_syn_raw["Total_Sand_pct"],
            "gravel_pct": df_syn_raw["Gravel_pct"],
            "MDD": df_syn_raw["Maximum_Dry_Density_g_cm3"],
            "OMC": df_syn_raw["Optimum_Moisture_Content_pct"],
            "CBR": df_syn_raw["Soaked_CBR_pct"],
            "is_experimental": 0,
        }
    )

    df_real["S_No"] = df_real["S_No"].astype(str)
    combined = pd.concat([df_real, df_syn], ignore_index=True)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    combined.to_csv(output_path, index=False)
    return combined


if __name__ == "__main__":
    df_combined = build_combined_dataset()
    print(f"Combined dataset saved: {len(df_combined)} total samples")
    print(f"  - Existing experimental samples: {(df_combined['is_experimental'] == 1).sum()}")
    print(f"  - Uploaded Indian Master samples: {(df_combined['is_experimental'] == 0).sum()}")
    print(f"  - CBR range: {df_combined['CBR'].min():.2f}% to {df_combined['CBR'].max():.2f}%")
