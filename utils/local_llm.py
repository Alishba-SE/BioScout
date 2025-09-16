import pyodbc
import random
from datetime import datetime, timedelta

# Database connection
conn = pyodbc.connect(
    "Driver={ODBC Driver 17 for SQL Server};"
    "Server=DESKTOP-PRMGS4A\\SQLEXPRESS;"
    "Database=BioScoutDB;"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()

# Islamabad species data (scientific name, common name)
species_list = [
    ("Panthera pardus", "Leopard"),
    ("Macaca mulatta", "Rhesus Macaque"),
    ("Pycnonotus leucogenys", "Himalayan Bulbul"),
    ("Milvus migrans", "Black Kite"),
    ("Canis aureus", "Golden Jackal"),
    ("Hystrix indica", "Indian Crested Porcupine"),
    ("Muntiacus muntjak", "Barking Deer"),
    ("Vulpes vulpes", "Red Fox"),
    ("Psittacula krameri", "Rose-ringed Parakeet"),
    ("Accipiter nisus", "Eurasian Sparrowhawk"),
    ("Felis chaus", "Jungle Cat"),
    ("Lepus nigricollis", "Indian Hare"),
    ("Boselaphus tragocamelus", "Nilgai"),
    ("Sus scrofa", "Wild Boar"),
    ("Herpestes edwardsii", "Indian Grey Mongoose"),
    ("Francolinus pondicerianus", "Grey Francolin"),
    ("Corvus splendens", "House Crow"),
    ("Acridotheres tristis", "Common Myna"),
    ("Copsychus saularis", "Oriental Magpie Robin"),
    ("Dendrocitta vagabunda", "Rufous Treepie")
]

# Islamabad locations (name, latitude, longitude)
locations = [
    ("Margalla Hills", 33.738, 73.055),
    ("Shakarparian Park", 33.709, 73.088),
    ("Rawal Lake", 33.694, 73.090),
    ("Saidpur Village", 33.743, 73.070),
    ("Trail 3", 33.735, 73.067),
    ("Trail 5", 33.743, 73.077),
    ("Daman-e-Koh", 33.742, 73.054),
    ("Pir Sohawa", 33.762, 73.072),
    ("Lake View Park", 33.692, 73.093),
    ("Fatima Jinnah Park", 33.699, 73.062)
]

# Generate and insert 200 records
for _ in range(200):
    species = random.choice(species_list)
    loc = random.choice(locations)
    
    # Generate random coordinates near the location
    latitude = round(loc[1] + random.uniform(-0.005, 0.005), 6)
    longitude = round(loc[2] + random.uniform(-0.005, 0.005), 6)
    
    # Random date in last 3 years
    date_observed = (datetime.now() - timedelta(days=random.randint(0, 1095))).date()
    
    # Generate image path and notes
    image_path = f"uploads/{species[1].replace(' ', '_').lower()}_{random.randint(1, 10)}.jpg"
    notes = random.choice([
        f"Spotted a {species[1].lower()} near {loc[0]}",
        f"Observed {random.randint(1, 5)} {species[1].lower()}s at {loc[0]}",
        f"Photographed a {species[1].lower()} in {loc[0]} area",
        f"Recorded {species[1].lower()} activity at {loc[0]}"
    ])
    
    created_at = datetime.now()
    
    # Insert record
    cursor.execute("""
        INSERT INTO observations (
            species_name, common_name, date_observed, latitude, longitude, 
            location, image_path, notes, source, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        species[0], species[1], date_observed, float(latitude), float(longitude),
        loc[0], image_path, notes, "system", created_at
    ))

# Commit and close
conn.commit()
cursor.close()
conn.close()

print("✅ Successfully inserted 200 dummy wildlife observations for Islamabad!")