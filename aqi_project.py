# AQI Breakpoints with the use of dictionary
# Total 8 parameters considered 
# b_lo, b_hi, i_lo, i_hi

AQI_BREAKPOINTS = {
    "PM2.5": [
        (0, 30, 0, 50),
        (31, 60, 51, 100),
        (61, 90, 101, 200),
        (91, 120, 201, 300),
        (121, 250, 301, 400),
        (250, float("inf"), 401, 500)
    ],
    "PM10": [
        (0, 50, 0, 50),
        (51, 100, 51, 100),
        (101, 250, 101, 200),
        (251, 350, 201, 300),
        (351, 430, 301, 400),
        (430, float("inf"), 401, 500)
    ],
    "NO2": [
        (0, 40, 0, 50),
        (41, 80, 51, 100),
        (81, 180, 101, 200),
        (181, 280, 201, 300),
        (281, 400, 301, 400),
        (400, float("inf"), 401, 500)
    ],
    "O3": [
        (0, 50, 0, 50),
        (51, 100, 51, 100),
        (101, 168, 101,200),
        (169, 168, 101, 200),
        (209, 748, 301, 400),
        (748, float("inf"), 401, 500)
    ],
    "CO": [
        (0.0, 1.0, 0, 50),
        (1.1, 2.0, 51, 100),
        (2.1, 10.0, 101, 200),
        (10.1, 17.0, 201, 300),
        (17.1, 34.0, 301, 400),
        (34.0, float('inf'), 401, 500)
    ],
    "SO2": [
        (0, 40, 0, 50),
        (41, 80, 51, 100),
        (81, 380, 101, 200),
        (381, 1600, 301, 400),
        (1600, float("inf"), 401, 500)
    ],
    "NH3": [
        (0, 200, 0, 50),
        (201, 400, 51, 100),
        (401, 800, 101, 200),
        (801, 1200, 201, 300),
        (1201, 1800, 301, 400),
        (1800, float("inf"), 401, 500)
    ],
    "Pb": [
        (0.0, 0.5, 0, 50),
        (0.6, 1.0, 51, 100),
        (1.1, 2.0, 101, 200),
        (2.1, 3.0, 201, 300),
        (3.1, 3.5, 301, 400),
        (3.5, float("inf"), 401, 500)
    ]

}

# Calculation of aqi

def calculate(pollutant, concentration):
    if pollutant not in AQI_BREAKPOINTS or concentration < 0:
        return None

    brackets = AQI_BREAKPOINTS[pollutant]
    for b_lo, b_hi, i_lo, i_hi in brackets:
        if b_lo <= concentration <= b_hi:
            if b_hi == float("inf"):
                return 500.0
            aqi = ((i_hi - i_lo) / (b_hi - b_lo)) * (concentration - b_lo) + i_lo
            return round(aqi, 2)
            
    return None

# Overall CPCB validations

def calculate_overall_aqi(readings):
    sub_indices = {}

    for pollutant, value in readings.items():
        if value is not None and value >= 0:
            score = calculate(pollutant, value)
            if score is not None:
                sub_indices[pollutant] = score

    # Minnimum 1 particulate matter present

    has_pm = ("PM2.5" in sub_indices) or ("PM10" in sub_indices)
    has_min_three = len(sub_indices) >= 3

    if not (has_pm and has_min_three):
        return {
            "status": "error",
            "message": "Valid AQI ke liye kam se kam 3 pollutants chahiye jisme PM2.5 ya PM10 zaroori hai."
        }

    # Sabse bada sub-index dominant banega
    prominent = max(sub_indices, key=sub_indices.get)
    final_aqi = round(sub_indices[prominent])

    # Category assign karna
    if final_aqi <= 50:
        category = "Good"
    elif final_aqi <= 100:
        category = "Satisfactory"
    elif final_aqi <= 200:
        category = "Moderate"
    elif final_aqi <= 300:
        category = "Poor"
    elif final_aqi <= 400:
        category = "Very Poor"
    else:
        category = "Severe"

    return {
        "status": "success",
        "aqi": final_aqi,
        "prominent_pollutant": prominent,
        "category": category,
        "all_sub_indices": sub_indices
    }


