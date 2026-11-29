"""Local files, declarative forms, and the approved offline food catalogue."""
import json
import os
from pathlib import Path
import hashlib
import tempfile
from dataclasses import dataclass

from models import (CATEGORIES, CURRENCIES, MEALS, PRIORITY, STATUS, ValidationError,
                    choice, clean_text, energy, make_item, normalized_name)


ACCENTS = {"Forest": "#426751", "Indigo": "#485F88", "Plum": "#76536D", "Clay": "#905B41"}
DEFAULTS = {"name": "", "accent": "Forest", "notifications": True, "currency": "KRW"}
EDUCATION = ("Assignment", "Test reminder", "Exam reminder", "Academic task", "Study note")
WORK = ("Work task", "Work shift", "Tutoring session", "Work reminder")
LIFE = {"Goals": "Personal goal", "Expenses": "Expense", "Exercise": "Exercise", "Food log": "Food log"}

# Field order determines the form layout. Choices also drive the read-only menus.
LABELS = {"title": "Title", "date": "Date (YYYY-MM-DD)", "clock": "Time (24-hour)",
          "end": "End time (optional)", "notes": "Notes", "status": "Status",
          "priority": "Priority", "remind": "Remind me when due", "target": "Target",
          "current": "Current progress", "sets": "Sets", "reps": "Repetitions",
          "weight": "Weight (kg)", "category": "Category", "amount": "Amount",
          "currency": "Currency", "grams": "Weight eaten (g)", "meal": "Meal"}
OPTIONS = {"status": STATUS, "priority": PRIORITY, "category": CATEGORIES,
           "currency": CURRENCIES, "meal": MEALS}
TASK_FIELDS = ("title", "date", "clock", "priority", "status", "remind", "notes")
PRESETS = {name: TASK_FIELDS for name in EDUCATION + WORK}
for kind in ("Work shift", "Tutoring session"):
    PRESETS[kind] = ("title", "date", "clock", "end", "priority", "status", "remind", "notes")
PRESETS.update({
    "Study note": ("title", "date", "notes"),
    "Personal goal": ("title", "date", "target", "current", "notes"),
    "Exercise": ("title", "date", "sets", "reps", "weight", "notes"),
    "Expense": ("date", "category", "amount", "currency", "notes"),
    "Food log": ("grams", "meal", "date", "notes"),
})


@dataclass(frozen=True)
class Food:
    name: str
    category: str
    kcal100: float
    preparation: str
    supplied_status: str
    publisher: str
    url: str
    reference: str
    original_note: str
    evidence: str
    review: str
    check_url: str


# The numeric column and supplied metadata reproduce khata_food_calories.csv.
# Evidence and review are separate editorial fields. The application's own verdict
# never comes from the uploader's Verification_Status column.
FOOD_ROWS = (
    ('Cooked white rice', 'Everyday Bengali foods', 130,
     'Cooked (boiled without added fat)',
     'Directly Verified',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'FDC ID 168878 (205 kcal per 158 g cup)',
     'Calculated from USDA standard portion: 205 / 158 * 100 = 129.75 kcal/100g (rounded to 130).',
     'Corroborated',
     'USDA FoodData Central record 168878 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/168878/nutrients',
    ),
    ('Chicken curry', 'Everyday Bengali foods', 180,
     'Cooked (ready to eat, gravy-based)',
     'Comparable Source',
     'Indian Meals Calories & Protein Chart',
     'https://www.scribd.com/document/938607448/Indian-Meals-Calories-Protein-Chart',
     'Standard South Asian Chicken Curry (180 kcal/100g)',
     'Standard bone-in/boneless South Asian chicken curry cooked with onion, spices, and oil.',
     'Secondary estimate',
     'The supplied chart lists a generic curry. The Bangladeshi chicken bhuna reference is a different, drier dish (207.13).',
     'https://www.banglajol.info/index.php/BRC/article/download/74573/49193',
    ),
    ('Beef curry', 'Everyday Bengali foods', 172,
     'Cooked (ready to eat, Bangladeshi beef bhuna)',
     'Recipe-Based Estimate',
     'Bioresearch Communications (Mili & Rahim, 2024)',
     'https://doi.org/10.3329/brc.v10i2.74573',
     'Beef Bhuna household recipe (846.86 g cooked yield)',
     'Calculated from Mili & Rahim (2024) recipe: 397.8 g beef (~250 kcal/100g) + 49.44 g soybean oil (884 kcal/100g) + 54.54 g onion (40 kcal/100g) + water/spices = 1,453.4 kcal / 846.86 g = 171.6 kcal/100g.',
     'Source discrepancy',
     'Table 4 gives 260.29 for cooked beef bhuna. The CSV uses a different yield and gives 172. Treat this entry as a personal estimate.',
     'https://www.banglajol.info/index.php/BRC/article/download/74573/49193',
    ),
    ('Masoor daal', 'Everyday Bengali foods', 120,
     'Cooked (boiled red lentils with light tempering)',
     'Comparable Source',
     'Indian Meals Calories & Protein Chart',
     'https://www.scribd.com/document/938607448/Indian-Meals-Calories-Protein-Chart',
     'Dal Tadka / Cooked Lentils (120 kcal/100g)',
     'Representative medium-thick cooked red lentil dal with light oil/onion tempering.',
     'Secondary estimate',
     'The chart lists dal tadka. Bangladesh entry 02_0015 gives 155 for boiled red lentils without tempering. Water and oil change this result.',
     'https://www.fao.org/fileadmin/templates/food_composition/documents/FCT_10_2_14_final_version.pdf',
    ),
    ('Moong daal', 'Everyday Bengali foods', 115,
     'Cooked (boiled mung lentils with light tempering)',
     'Comparable Source',
     'USDA FoodData Central / South Asian FCT',
     'https://fdc.nal.usda.gov/',
     'Cooked mature mung beans + light oil tempering',
     'Cooked mung beans (~105 kcal/100g) plus ~1% added cooking oil/tempering (~115 kcal/100g).',
     'Recipe estimate',
     'Boiled mung beans alone are 105 (FDC 174257). The uploaded estimate includes tempering and an assumed oil proportion.',
     'https://fdc.nal.usda.gov/food-details/174257/nutrients',
    ),
    ('Mixed vegetable curry', 'Everyday Bengali foods', 95,
     'Cooked (stir-fried/simmered mixed vegetables in oil)',
     'Comparable Source',
     'Indian Meals Calories & Protein Chart',
     'https://www.scribd.com/document/938607448/Indian-Meals-Calories-Protein-Chart',
     'Comparable Bhindi Masala (90) / Aloo Gobi (100)',
     'Midpoint estimate for Bengali mixed vegetable curry (labra/sabzi) cooked with moderate vegetable oil.',
     'Secondary estimate',
     'The CSV averages two different vegetable dishes. The actual vegetables and oil are unspecified.',
     'https://www.scribd.com/document/938607448/Indian-Meals-Calories-Protein-Chart',
    ),
    ('Potato curry', 'Everyday Bengali foods', 105,
     'Cooked (potatoes simmered in spiced oil gravy)',
     'Recipe-Based Estimate',
     'USDA FoodData Central / South Asian Recipe',
     'https://fdc.nal.usda.gov/',
     'Boiled potato (87 kcal/100g) + 3% oil + onion/spices',
     'Calculated from 75% potato, 15% water/gravy, 7% onion/tomato, and 3% soybean oil (~105 kcal/100g).',
     'Source discrepancy',
     'The stated potato and oil weights supply 91.77 kcal before onion/tomato. The listed recipe does not substantiate 105.',
     'https://fdc.nal.usda.gov/',
    ),
    ('Fish curry', 'Everyday Bengali foods', 170,
     'Cooked (fish pieces simmered in spiced oil gravy)',
     'Comparable Source',
     'Indian Meals Calories & Protein Chart',
     'https://www.scribd.com/document/938607448/Indian-Meals-Calories-Protein-Chart',
     'Standard South Asian Fish Curry (170 kcal/100g)',
     'Representative freshwater/rohu fish curry cooked with mustard or soybean oil and spices.',
     'Secondary estimate',
     'The supplied chart is a secondary reference. Species, oil and gravy proportions are unspecified.',
     'https://www.scribd.com/document/938607448/Indian-Meals-Calories-Protein-Chart',
    ),
    ('Egg curry', 'Everyday Bengali foods', 150,
     'Cooked (boiled eggs simmered in spiced onion-oil gravy)',
     'Comparable Source',
     'Indian Meals Calories & Protein Chart',
     'https://www.scribd.com/document/938607448/Indian-Meals-Calories-Protein-Chart',
     'Standard South Asian Egg Curry (150 kcal/100g)',
     'Representative whole boiled eggs in spiced onion-tomato-oil gravy.',
     'Secondary estimate',
     'The supplied chart gives a generic value. A published restaurant recipe (entry 930) has a different energy density.',
     'https://bn.barbequenation.com/sites/default/files/2025-04/BNHL%20as%20on%2014.04.2025.pdf',
    ),
    ('Fried egg', 'Everyday Bengali foods', 196,
     'Cooked (whole chicken egg pan-fried in fat)',
     'Directly Verified',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'FDC ID 173423 (180 kcal per 92 g / 2 large eggs)',
     'Calculated from USDA standard portion: 180 / 92 * 100 = 195.65 kcal/100g (rounded to 196).',
     'Corroborated',
     'USDA FoodData Central record 173423 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/173423/nutrients',
    ),
    ('Boiled egg', 'Everyday Bengali foods', 155,
     'Cooked (hard-boiled whole chicken egg, peeled)',
     'Directly Verified',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'FDC ID 173424 (155 kcal per 100 g / 2 large eggs)',
     'Direct USDA FoodData Central value for peeled hard-boiled egg.',
     'Corroborated',
     'USDA FoodData Central record 173424 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/173424/nutrients',
    ),
    ('Aloo bhorta', 'Everyday Bengali foods', 138,
     'Cooked (mashed boiled potato with mustard oil, onion, chili)',
     'Recipe-Based Estimate',
     'USDA FoodData Central / Standard Bengali Recipe',
     'https://fdc.nal.usda.gov/',
     '82% boiled potato + 7% mustard oil + 8% onion + 3% chili/salt',
     'Calculated as 0.82*87 + 0.07*884 + 0.08*40 + 0.03*40 = 137.6 kcal/100g (rounded to 138).',
     'Recipe estimate',
     'The listed final ingredient fractions give 137.62, rounded to 138. The published Bangladesh potato mash uses less oil and gives 84 (05_0021).',
     'https://www.fao.org/fileadmin/templates/food_composition/documents/FCT_10_2_14_final_version.pdf',
    ),
    ('Begun bhorta', 'Everyday Bengali foods', 110,
     'Cooked (roasted mashed eggplant with mustard oil, onion, chili)',
     'Comparable Source',
     'Indian Meals Calories & Protein Chart',
     'https://www.scribd.com/document/938607448/Indian-Meals-Calories-Protein-Chart',
     'Baingan Bharta (110 kcal/100g)',
     'Roasted eggplant mashed with ~7-8% mustard oil, raw onion, and chili.',
     'Secondary estimate',
     'An analogous branded roasted eggplant dish gives 150 kcal per 142 g. Mustard oil and other ingredients differ.',
     'https://international.haldiram.com/namkeen-and-savories/ready-to-eat/baigan-bharta',
    ),
    ('Cucumber and tomato salad', 'Everyday Bengali foods', 16,
     'Raw (fresh chopped cucumber and tomato)',
     'Recipe-Based Estimate',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     '50% raw cucumber (15 kcal/100g) + 50% raw tomato (17.9 kcal/100g)',
     'Calculated from USDA raw cucumber (45 kcal/301g) and tomato (22 kcal/123g) without oil dressing.',
     'Recipe estimate',
     'Equal raw weights, no dressing. The two supplied portion conversions average about 16.4 kcal/100 g.',
     'https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg11.pdf',
    ),
    ('Roti', 'Everyday Bengali foods', 272,
     'Cooked (dry-griddled whole wheat flatbread)',
     'Recipe-Based Estimate',
     'USDA FoodData Central / Standard Atta Recipe',
     'https://fdc.nal.usda.gov/',
     '100 g whole wheat atta (340 kcal) + water -> 125 g cooked yield',
     'Calculated as 340 / 1.25 = 272 kcal/100g for dry-roasted whole wheat chapati/roti without added ghee.',
     'Recipe estimate',
     'Calculation assumes a 125 g cooked yield. Bangladesh entry 01_0042 gives 246 for its griddled recipe.',
     'https://www.fao.org/fileadmin/templates/food_composition/documents/FCT_10_2_14_final_version.pdf',
    ),
    ('White bread', 'Fast foods and snacks', 266,
     'Ready to eat (commercially baked sliced white bread)',
     'Directly Verified',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'USDA White Bread (77 kcal per 29 g slice)',
     'Calculated from USDA standard slice: 77 / 29 * 100 = 265.5 kcal/100g (rounded to 266).',
     'Corroborated',
     'USDA FoodData Central record 174924 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/174924/nutrients',
    ),
    ('Paratha', 'Fast foods and snacks', 325,
     'Cooked (pan-fried layered wheat flatbread with oil/ghee)',
     'Recipe-Based Estimate',
     'USDA FoodData Central / Standard Recipe',
     'https://fdc.nal.usda.gov/',
     '100 g wheat flour (348 kcal) + 15 g oil/ghee (133 kcal) + water -> 148 g yield',
     'Calculated as (348 + 132.6) / 1.48 = 324.7 kcal/100g (rounded to 325).',
     'Recipe estimate',
     'The flour and oil calculation gives 324.7 with the stated 148 g yield. Actual pan oil and water loss can differ.',
     'https://fdc.nal.usda.gov/',
    ),
    ('Instant ramen', 'Fast foods and snacks', 89,
     'Cooked (prepared with soup/broth)',
     'Comparable Source',
     'Korean MFDS / Public Nutrition Data',
     'https://tabaq.ai/ko/dishes/',
     'Korean prepared ramyeon (451 kcal/550 g to 528 kcal/550 g)',
     'Mean of Korean MFDS-derived prepared ramen values including broth: (82 + 96) / 2 = 89 kcal/100g (dry block is ~450 kcal/100g).',
     'Recipe estimate',
     'The 89 is a midpoint. The Korean Diabetes Association gives 451 kcal in 550 g of prepared ramyeon (82 per 100 g).',
     'https://new.diabetes.or.kr/general/dietary/dietary_05.php?con=2&sub=5',
    ),
    ('Fried noodles', 'Fast foods and snacks', 165,
     'Cooked (stir-fried wheat noodles with oil and vegetables)',
     'Recipe-Based Estimate',
     'USDA FoodData Central / Standard Recipe',
     'https://fdc.nal.usda.gov/',
     '78% boiled noodles (158 kcal/100g) + 4.5% oil (884 kcal/100g) + 17.5% veg',
     'Calculated as 0.78*158 + 0.045*884 + 0.175*25 = 167.4 -> ~165 kcal/100g standard chow mein/stir-fried noodles.',
     'Source discrepancy',
     'The listed cooked fractions give 167.4, while the CSV uses 165. Oil and vegetable proportions affect the result.',
     'https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg36.pdf',
    ),
    ('Mashed potato', 'Fast foods and snacks', 113,
     'Cooked (boiled potatoes mashed with whole milk and butter)',
     'Comparable Source',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'USDA Potatoes, mashed, home-prepared with whole milk and butter',
     'Standard prepared mashed potatoes (~113 kcal/100g).',
     'Corroborated',
     'USDA FoodData Central record 168555 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/168555/nutrients',
    ),
    ('Pasta', 'Fast foods and snacks', 158,
     'Cooked (boiled enriched pasta, drained, no sauce)',
     'Recipe-Based Estimate',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'Dry enriched pasta (371 kcal/100g) at 2.35x cooked yield',
     'Calculated from standard dry durum wheat pasta hydration yield: 371 / 2.35 = 157.9 kcal/100g (rounded to 158).',
     'Corroborated',
     'USDA SR28, NDB 20121, gives 158 for cooked enriched pasta without added salt.',
     'https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg20.pdf',
    ),
    ('Chicken burger', 'Fast foods and snacks', 223,
     'Cooked (ready-to-eat breaded chicken patty sandwich)',
     'Comparable Source',
     "McDonald's Korea Nutrition Information",
     'https://www.mcdonalds.co.kr/kor/menu/information/nutrition',
     'Standard Chicken Burger per 100 g (223 kcal)',
     "Direct per-100g nutrition value from McDonald's Korea menu nutrition table.",
     'Secondary estimate',
     'The supplied link does not identify the burger and its gram serving. A different McChicken formulation must not be treated as an exact match.',
     'https://www.mcdonalds.co.kr/kor/menu/information/nutrition',
    ),
    ('Beef burger', 'Fast foods and snacks', 263,
     'Cooked (ready-to-eat fast-food hamburger with condiments)',
     'Directly Verified',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'USDA Fast-food hamburger (255 kcal per 97 g)',
     'Calculated from USDA standard portion: 255 / 97 * 100 = 262.9 kcal/100g (rounded to 263).',
     'Corroborated',
     'USDA SR, NDB 21108, single regular patty with condiments, gives 263 per 100 g.',
     'https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg21.pdf',
    ),
    ('Chicken sandwich', 'Fast foods and snacks', 235,
     'Ready to eat (chicken breast/fillet sandwich with bread and spread)',
     'Comparable Source',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'USDA Fast-food / deli chicken sandwich',
     'Representative ready-to-eat chicken sandwich with bun/bread and mayonnaise/sauce (~235 kcal/100g).',
     'Secondary estimate',
     'The original entry does not identify a particular USDA record. Grilled fillet sandwich FDC 2707005 gives 226 for another preparation.',
     'https://fdc.nal.usda.gov/food-details/2707005/nutrients',
    ),
    ('French fries', 'Fast foods and snacks', 312,
     'Cooked (deep-fried potato strips in vegetable oil)',
     'Comparable Source',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'USDA Fast foods, potato, french fried in vegetable oil',
     'Standard fast-food deep-fried french fries (~312 kcal/100g).',
     'Corroborated',
     'USDA FoodData Central record 170698 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/170698/nutrients',
    ),
    ('Kimchi (김치)', 'Everyday Korean foods', 18,
     'Fermented (ready-to-eat napa cabbage baechu kimchi)',
     'Comparable Source',
     'Korean MFDS / RDA Food Composition Database',
     'https://www.nics.go.kr/food/eng/fctCustTbl/fctCustTblEng',
     'Baechu Kimchi (배추김치, 18 kcal/100g)',
     'Standard fermented napa cabbage kimchi from Korean national food composition data.',
     'Secondary estimate',
     'A specific national-table entry establishing 18 for this preparation was not identified. Fermentation and ingredients vary.',
     'https://www.nics.go.kr/food/eng/fctCustTbl/fctCustTblEng',
    ),
    ('Kimbap (김밥)', 'Everyday Korean foods', 140,
     'Ready to eat (rolled rice, vegetables, egg, ham/imitation crab in seaweed)',
     'Directly Verified',
     'Korean MFDS / Public Nutrition Data',
     'https://www.haniseoul.com/ko/blogs/korean-food-calories-and-nutrition-guide',
     'Kimbap (김밥, 322 kcal per 230 g roll)',
     'Calculated from Korean MFDS standard portion: 322 / 230 * 100 = 140.0 kcal/100g.',
     'Corroborated',
     'The Korean Diabetes Association serving is 323 kcal per 230 g, or 140 when rounded to a whole kcal/100 g.',
     'https://new.diabetes.or.kr/general/dietary/dietary_05.php?con=2&sub=5',
    ),
    ('Bibimbap (비빔밥)', 'Everyday Korean foods', 142,
     'Cooked (mixed rice with seasoned vegetables, beef, egg, gochujang)',
     'Directly Verified',
     'Korean MFDS / Public Nutrition Data',
     'https://tabaq.ai/ko/dishes/',
     'Bibimbap (비빔밥, 582 kcal per 410 g bowl)',
     'Calculated from Korean MFDS standard portion: 582 / 410 * 100 = 141.95 kcal/100g (rounded to 142).',
     'Secondary estimate',
     'The CSV serving gives 142 after rounding. The MFDS restaurant reference uses a different bowl (707 kcal per 500 g).',
     'https://www.foodsafetykorea.go.kr/upload/20150824/20150824011539_1440389739434.pdf',
    ),
    ('Kimchi fried rice (김치볶음밥)', 'Everyday Korean foods', 175,
     'Cooked (stir-fried rice with kimchi, oil, and toppings)',
     'Comparable Source',
     'Korean MFDS / Public Nutrition Data',
     'https://www.foodsafetykorea.go.kr/fcdb/',
     'Kimchi Bokkeumbap (김치볶음밥, ~175 kcal/100g)',
     'Representative Korean MFDS value for stir-fried kimchi rice.',
     'Secondary estimate',
     'The supplied generic figure is 175. A published Korean restaurant sample has 755 kcal in 500 g (151 per 100 g).',
     'https://www.foodsafetykorea.go.kr/upload/20150824/20150824011539_1440389739434.pdf',
    ),
    ('Doenjang-jjigae (된장찌개)', 'Everyday Korean foods', 46,
     'Cooked (boiled soybean paste stew with tofu, vegetables, broth)',
     'Directly Verified',
     'Korean MFDS / Public Nutrition Data',
     'https://www.haniseoul.com/ko/blogs/korean-food-calories-and-nutrition-guide',
     'Doenjang-jjigae (된장찌개, 92 kcal per 200 g)',
     'Calculated from Korean MFDS standard portion: 92 / 200 * 100 = 46.0 kcal/100g (corroborated by 85 kcal/184 g = 46.2).',
     'Secondary estimate',
     'The supplied serving gives 46. The MFDS restaurant reference uses 145 kcal per 400 g (about 36).',
     'https://www.foodsafetykorea.go.kr/upload/20150824/20150824011539_1440389739434.pdf',
    ),
    ('Kimchi-jjigae (김치찌개)', 'Everyday Korean foods', 61,
     'Cooked (boiled kimchi stew with pork/tofu and broth)',
     'Directly Verified',
     'Korean MFDS / Public Nutrition Data',
     'https://tabaq.ai/ko/dishes/',
     'Kimchi-jjigae (김치찌개, 122 kcal per 200 g)',
     'Calculated from Korean MFDS standard portion: 122 / 200 * 100 = 61.0 kcal/100g.',
     'Corroborated',
     'MFDS restaurant food table 017 reports 61 kcal per 100 g for kimchi stew.',
     'https://www.foodsafetykorea.go.kr/upload/20150824/20150824011539_1440389739434.pdf',
    ),
    ('Tteokbokki (떡볶이)', 'Everyday Korean foods', 144,
     'Cooked (simmered rice cakes in sweet-spicy gochujang sauce)',
     'Directly Verified',
     'Korean MFDS / Public Nutrition Data',
     'https://www.haniseoul.com/ko/blogs/korean-food-calories-and-nutrition-guide',
     'Tteokbokki (떡볶이, 259 kcal per 180 g)',
     'Calculated from Korean MFDS standard portion: 259 / 180 * 100 = 143.9 kcal/100g (corroborated by 183 kcal/127 g = 144.1).',
     'Corroborated',
     'The Korean Diabetes Association serving is 260 kcal per 180 g, giving 144 per 100 g after rounding.',
     'https://new.diabetes.or.kr/general/dietary/dietary_05.php?con=2&sub=5',
    ),
    ('Mandu (만두)', 'Everyday Korean foods', 185,
     'Cooked (steamed/boiled pork and vegetable dumplings)',
     'Comparable Source',
     'Korean MFDS / RDA Food Composition Database',
     'https://www.foodsafetykorea.go.kr/fcdb/',
     'Steamed Gogi-mandu (고기만두, ~185 kcal/100g)',
     'Representative Korean MFDS value for steamed/boiled meat-and-vegetable mandu (pan-fried gun-mandu is higher at ~230 kcal/100g).',
     'Secondary estimate',
     'The CSV uses 185. MFDS restaurant food table 081 gives 181 per 100 g for its meat dumplings.',
     'https://www.foodsafetykorea.go.kr/upload/20150824/20150824011539_1440389739434.pdf',
    ),
    ('Eomuk (어묵)', 'Everyday Korean foods', 140,
     'Cooked / ready to eat (processed surimi fish cake)',
     'Comparable Source',
     'Korean MFDS / RDA Food Composition Database',
     'https://www.foodsafetykorea.go.kr/fcdb/',
     'Processed fish cake (어묵, ~140 kcal/100g)',
     'Representative Korean MFDS/RDA value for standard sheet/skewer fish cake.',
     'Secondary estimate',
     'The linked portal lacks an exact product identifier for 140. Fish content and added starch vary.',
     'https://www.foodsafetykorea.go.kr/fcdb/',
    ),
    ('Miyeok-guk (미역국)', 'Everyday Korean foods', 35,
     'Cooked (boiled wakame seaweed soup with beef and broth)',
     'Comparable Source',
     'Korean MFDS / RDA Food Composition Database',
     'https://www.foodsafetykorea.go.kr/fcdb/',
     'Sogogi Miyeok-guk (소고기미역국, ~35 kcal/100g)',
     'Representative Korean MFDS value for beef seaweed soup including broth.',
     'Secondary estimate',
     'The CSV has no source record for the 35 figure. The beef and broth proportions affect soup energy density.',
     'https://www.foodsafetykorea.go.kr/fcdb/',
    ),
    ('Chicken biryani', 'Traditional Bangladeshi foods', 200,
     'Cooked (spiced rice and chicken cooked with oil/ghee)',
     'Comparable Source',
     'Indian Meals Calories & Protein Chart',
     'https://www.scribd.com/document/938607448/Indian-Meals-Calories-Protein-Chart',
     'Chicken Biryani (200 kcal/100g)',
     'Standard South Asian chicken biryani with aromatic rice, chicken, spices, and oil/ghee.',
     'Secondary estimate',
     'An operator-published cooked Kolkata chicken biryani (entry 1061) has 193.56 per 100 g; the supplied figure is 200.',
     'https://bn.barbequenation.com/sites/default/files/2025-04/BNHL%20as%20on%2014.04.2025.pdf',
    ),
    ('Kacchi biryani', 'Traditional Bangladeshi foods', 235,
     'Cooked (dum-cooked marinated mutton, chinigura rice, potato, ghee)',
     'Recipe-Based Estimate',
     'USDA FoodData Central / Bangladeshi Recipe',
     'https://fdc.nal.usda.gov/',
     'Mutton + chinigura rice + ghee/oil + potato dum recipe',
     'Higher fat content than chicken biryani due to bone-in mutton, ghee/oil, and fried potatoes (~235 kcal/100g).',
     'Unsubstantiated estimate',
     'The supplied recipe has no ingredient weights or finished yield. A different restaurant mutton biryani (entry 666) gives 214.16.',
     'https://bn.barbequenation.com/sites/default/files/2025-04/BNHL%20as%20on%2014.04.2025.pdf',
    ),
    ('Beef tehari', 'Traditional Bangladeshi foods', 188,
     'Cooked (spiced rice and small beef cubes cooked in mustard/soybean oil)',
     'Recipe-Based Estimate',
     'Bioresearch Communications (Mili & Rahim, 2024)',
     'https://doi.org/10.3329/brc.v10i2.74573',
     'Bangladeshi Beef Biriyani/Tehari household recipe (~540 g yield)',
     'Calculated from Mili & Rahim (2024) recipe: 150 g rice (356 kcal/100g) + 100 g beef (250 kcal/100g) + 25 g oil (884 kcal/100g) + 25 g onion = 1,015 kcal / 540 g = 188.0 kcal/100g.',
     'Recipe estimate',
     'The arithmetic is reproducible for the assumed 540 g yield. The cited paper measured beef biriyani (161.74), a different dish.',
     'https://www.banglajol.info/index.php/BRC/article/download/74573/49193',
    ),
    ('Bhuna khichuri', 'Traditional Bangladeshi foods', 154,
     'Cooked (roasted rice and lentils cooked with oil/ghee and spices)',
     'Comparable Source',
     'Glu-Scan / Arcturatech / FCTB 2013',
     'https://gluscan.com/en/nutrition/bhuna-khichuri-nutrition/',
     'Bhuna Khichuri (154 kcal/100g; FCTB Khichuri 163 kcal/100g)',
     'Closely aligned across published Bangladeshi khichuri analyses (153-163 kcal/100g).',
     'Secondary estimate',
     'The Bangladesh table gives 163 for plain khichuri (01_0035). That recipe cannot directly establish 154 for bhuna khichuri.',
     'https://www.fao.org/fileadmin/templates/food_composition/documents/FCT_10_2_14_final_version.pdf',
    ),
    ('Polao', 'Traditional Bangladeshi foods', 133,
     'Cooked (aromatic rice sauteed in oil/ghee and simmered with aromatics)',
     'Recipe-Based Estimate',
     'Bioresearch Communications (Mili & Rahim, 2024)',
     'https://doi.org/10.3329/brc.v10i2.74573',
     'Plain Polao household recipe (553.59 g cooked yield)',
     'Calculated from Mili & Rahim (2024) recipe: 155.96 g sunned rice (356 kcal/100g) + 19.88 g soybean oil (884 kcal/100g) + 18.01 g onion = 738.1 kcal / 553.59 g = 133.3 kcal/100g.',
     'Source discrepancy',
     'Table 4 of the named paper reports 136.41 per 100 g for plain polao. The supplied 133 is an ingredient estimate.',
     'https://www.banglajol.info/index.php/BRC/article/download/74573/49193',
    ),
    ('Morog polao', 'Traditional Bangladeshi foods', 195,
     'Cooked (aromatic polao rice cooked with chicken, ghee/oil, yogurt)',
     'Recipe-Based Estimate',
     'USDA FoodData Central / Bangladeshi Recipe',
     'https://fdc.nal.usda.gov/',
     'Aromatic rice + chicken + ghee/oil + yogurt recipe',
     'Richer than plain polao due to chicken pieces, ghee/oil, and beresta (fried onions) (~195 kcal/100g).',
     'Unsubstantiated estimate',
     'The supplied recipe lists ingredients without weights or a finished yield. The 195 figure could not be independently established.',
     'https://fdc.nal.usda.gov/',
    ),
    ('Bulgogi (불고기)', 'Special Korean dishes', 170,
     'Cooked (marinated thinly sliced beef stir-fried/grilled)',
     'Directly Verified',
     'Korean MFDS / Public Nutrition Data',
     'https://www.haniseoul.com/ko/blogs/korean-food-calories-and-nutrition-guide',
     'Sobulgogi (소불고기, 340 kcal per 200 g)',
     'Calculated from Korean MFDS standard portion: 340 / 200 * 100 = 170.0 kcal/100g.',
     'Secondary estimate',
     'A secondary guide reproduces 170 for beef bulgogi. The exact MFDS entry underlying it was not established.',
     'https://www.haniseoul.com/services/korean-food-calories',
    ),
    ('Japchae (잡채)', 'Special Korean dishes', 148,
     'Cooked (stir-fried sweet potato glass noodles with vegetables and beef)',
     'Comparable Source',
     'Korean MFDS / RDA Food Composition Database',
     'https://www.foodsafetykorea.go.kr/fcdb/',
     'Japchae (잡채, ~148 kcal/100g)',
     'Representative Korean MFDS value for stir-fried glass noodles with sesame oil, vegetables, and meat.',
     'Secondary estimate',
     'MFDS record D110-492000000-0001 gives 146 for its recipe. The supplied rounded generic figure is 148.',
     'https://various.foodsafetykorea.go.kr/nutrient/general/food/detail.do?searchFoodCd=D110-492000000-0001&searchMonthCd=AVG&searchRegionCd=ZZ',
    ),
    ('Samgyetang (삼계탕)', 'Special Korean dishes', 105,
     'Cooked (whole young chicken ginseng soup with glutinous rice and broth)',
     'Comparable Source',
     'Korean MFDS / RDA Food Composition Database',
     'https://www.foodsafetykorea.go.kr/fcdb/',
     'Samgyetang (삼계탕, ~105 kcal/100g)',
     'Representative Korean MFDS value per 100 g edible portion including broth and rice stuffing.',
     'Secondary estimate',
     'The source link does not identify a recipe yielding 105. The edible chicken, stuffing and broth proportions matter.',
     'https://www.foodsafetykorea.go.kr/fcdb/',
    ),
    ('Galbitang (갈비탕)', 'Special Korean dishes', 72,
     'Cooked (clear beef short rib soup with broth)',
     'Comparable Source',
     'Korean MFDS / RDA Food Composition Database',
     'https://www.foodsafetykorea.go.kr/fcdb/',
     'Galbitang (갈비탕, ~72 kcal/100g)',
     'Representative Korean MFDS value per 100 g edible portion including soup broth.',
     'Secondary estimate',
     'The source link does not identify a recipe yielding 72 for the edible short rib soup.',
     'https://www.foodsafetykorea.go.kr/fcdb/',
    ),
    ('Korean fried chicken (치킨)', 'Special Korean dishes', 301,
     'Cooked (deep-fried battered/breaded chicken pieces)',
     'Directly Verified',
     'Korean MFDS / Public Nutrition Data',
     'https://tabaq.ai/ko/dishes/',
     'Fried Chicken (후라이드 치킨, 518 kcal per 172 g / 1,084 kcal per 360 g)',
     'Calculated from Korean MFDS standard portions: 518 / 172 * 100 = 301.2 kcal/100g and 1,084 / 360 * 100 = 301.1 kcal/100g.',
     'Secondary estimate',
     'The supplied portion conversions agree with 301. MFDS record D212-549000000-0144 gives 270 for another fried chicken.',
     'https://various.foodsafetykorea.go.kr/nutrient/general/food/detail.do?searchFoodCd=D212-549000000-0144&searchMonthCd=AVG&searchRegionCd=ZZ',
    ),
    ('Chicken breast', 'Gym and nutrition basics', 165,
     'Cooked (roasted/grilled skinless boneless chicken breast)',
     'Directly Verified',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'FDC ID 171477 (Chicken breast, roasted, skinless: 165 kcal/100g)',
     'Direct USDA FoodData Central value for cooked skinless chicken breast (raw is ~110-120 kcal/100g).',
     'Corroborated',
     'USDA FoodData Central record 171477 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/171477/nutrients',
    ),
    ('Oats', 'Gym and nutrition basics', 379,
     'Dry (raw rolled oats)',
     'Comparable Source',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'USDA Oats, regular and quick, unenriched, dry',
     'Dry rolled oats (~379 kcal/100g); when cooked with water into porridge/oatmeal (FDC 175167), energy density is ~71 kcal/100g.',
     'Corroborated',
     'USDA FoodData Central record 173904 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/173904/nutrients',
    ),
    ('Banana', 'Gym and nutrition basics', 89,
     'Raw (fresh ripe banana, peeled edible portion)',
     'Directly Verified',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'FDC ID 173944 (105 kcal per 118 g medium banana)',
     'Calculated from USDA standard medium banana: 105 / 118 * 100 = 88.98 kcal/100g (rounded to 89).',
     'Corroborated',
     'USDA FoodData Central record 173944 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/173944/nutrients',
    ),
    ('Whole milk', 'Gym and nutrition basics', 61,
     'Ready to drink (fluid whole cow milk, ~3.25% fat)',
     'Directly Verified',
     'USDA FoodData Central',
     'https://fdc.nal.usda.gov/',
     'USDA Whole Milk (149 kcal per 244 g cup)',
     'Calculated from USDA standard cup: 149 / 244 * 100 = 61.07 kcal/100g (FCTB 2013 cow whole milk is 63 kcal/100g).',
     'Corroborated',
     'USDA FoodData Central record 171265 supports this energy density for the stated preparation.',
     'https://fdc.nal.usda.gov/food-details/171265/nutrients',
    ),
)
BUILTIN = {row[0]: Food(*row) for row in FOOD_ROWS}


def search_foods(query, personal):
    """Search English, Hangul and category names; return (name, personal) pairs."""
    query = " ".join(query.casefold().split())
    matches = [(name, False) for name, food in BUILTIN.items()
               if query in (name + " " + food.category).casefold()]
    return matches + [(name, True) for name in personal if query in name.casefold()]


def valid_settings(settings):
    if not isinstance(settings, dict):
        raise ValidationError("Invalid preferences.")
    value = {**DEFAULTS, **settings}
    name = clean_text(value["name"], "Display name", required=False)
    if len(name) > 40:
        raise ValidationError("Use up to 40 characters for your display name.")
    if type(value["notifications"]) is not bool:
        raise ValidationError("Invalid notification preference.")
    return {"name": name, "accent": choice(value["accent"], ACCENTS, "Accent"),
            "notifications": value["notifications"],
            "currency": choice(value["currency"], CURRENCIES, "Currency")}


class WorkspaceBusy(OSError):
    pass


class Store:
    """Use one writer per workspace. The OS releases the lock even after a crash."""
    def __init__(self, directory=None):
        self.directory = Path(directory or Path(__file__).resolve().parent / "data")
        self.directory.mkdir(parents=True, exist_ok=True)
        self.warnings = []
        self.damaged = set()
        self.lock = None
        self._lock_workspace()
        try:
            self.items = self._read("items", self._item_pair)
            self.personal = self._read("my_foods", self._food_pair)
            saved = self._read("settings", self._settings_pair)
            self.settings = saved.get("preferences", DEFAULTS.copy())
            if not saved and "settings" not in self.damaged:
                self.save_settings(self.settings)
        except BaseException:
            self.close()
            raise

    def _lock_workspace(self):
        key = hashlib.sha256(os.fsencode(str(self.directory.resolve()))).hexdigest()
        path = Path(tempfile.gettempdir()) / ("khata-" + key + ".lock")
        self.lock = path.open("a+b")
        try:
            if os.name == "nt":
                import msvcrt
                if not self.lock.tell():
                    self.lock.write(b"0")
                    self.lock.flush()
                self.lock.seek(0)
                msvcrt.locking(self.lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.close()
            raise WorkspaceBusy("This workspace is already open or could not be locked. Close its other window and try again.") from None

    def close(self):
        if self.lock is not None:
            self.lock.close()
            self.lock = None

    def _item_pair(self, row):
        if "id" not in row:
            raise ValidationError("Missing saved identifier.")
        item = make_item(row)
        return item.id, item

    def _food_pair(self, row):
        name = clean_text(row["name"], "Food name")
        key = normalized_name(name)
        if key in {normalized_name(n) for n in BUILTIN}:
            raise ValidationError("That name belongs to a built-in food.")
        return name, energy(row["kcal100"])

    def _settings_pair(self, row):
        return "preferences", valid_settings(row)

    def _read(self, table, parse):
        # A tab separates the format version from one JSON object. JSON escapes
        # embedded tabs and newlines, so one bad physical line cannot swallow another.
        path = self.directory / (table + ".txt")
        path.touch(exist_ok=True)
        result, seen, bad = {}, set(), []
        with path.open("rb") as file:
            for index, line in enumerate(file, 1):
                if not line.strip():
                    continue
                try:
                    version, payload = line.decode("utf-8").rstrip("\r\n").split("\t", 1)
                    if version != "1":
                        raise ValueError
                    row = json.loads(payload)
                    if not isinstance(row, dict):
                        raise ValueError
                    key, value = parse(row)
                    identity = normalized_name(key) if table == "my_foods" else key
                    if identity in seen:
                        raise ValueError
                    seen.add(identity)
                    result[key] = value
                except (ValueError, KeyError, TypeError, OverflowError, RecursionError):
                    bad.append(str(index))
        if bad:
            self.damaged.add(table)
            self.warnings.append(f"{path.name}: skipped line(s) {', '.join(bad[:12])}. "
                                 "A backup will be kept before the next save.")
        return result

    def _write(self, table, rows):
        if self.lock is None:
            raise OSError("The workspace has been closed.")
        path = self.directory / (table + ".txt")
        if table in self.damaged and path.exists():
            # Preserve the exact damaged file before replacing it with valid rows.
            with tempfile.NamedTemporaryFile(dir=self.directory, prefix=table + "-",
                                             suffix=".bak", delete=False) as backup:
                backup.write(path.read_bytes())
                backup.flush()
                os.fsync(backup.fileno())
            self.damaged.remove(table)
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                             dir=self.directory, delete=False) as file:
                temp_path = file.name
                for row in rows:
                    file.write("1\t" + json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp_path, path)
        finally:
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)

    def save_items(self, changed, deleted=()):
        updated = self.items.copy()
        for item_id in deleted:
            del updated[item_id]
        for item in changed:
            updated[item.id] = item
        self._write("items", (item.to_row() for item in updated.values()))
        self.items = updated

    def save_food(self, name, kcal100):
        name, value = self._food_pair({"name": name, "kcal100": kcal100})
        if normalized_name(name) in {normalized_name(n) for n in self.personal}:
            raise ValidationError("A personal food with this name already exists.")
        self._set_foods({**self.personal, name: value})

    def delete_food(self, name):
        if name not in self.personal:
            raise ValidationError("Choose one of your saved personal foods.")
        updated = self.personal.copy()
        del updated[name]
        self._set_foods(updated)

    def _set_foods(self, foods):
        self._write("my_foods", ({"name": n, "kcal100": v} for n, v in foods.items()))
        self.personal = foods

    def save_settings(self, settings):
        settings = valid_settings(settings)
        self._write("settings", [settings])
        self.settings = settings
