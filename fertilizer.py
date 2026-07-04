def get_fertilizer(crop):

    fertilizer = {

        "rice": "Urea + DAP + Potash",

        "maize": "NPK 20-20-20",

        "wheat": "Urea + SSP",

        "cotton": "Ammonium Sulphate",

        "millet": "Organic Compost",

        "sugarcane": "NPK 19-19-19"

    }

    return fertilizer.get(crop, "Organic Manure")