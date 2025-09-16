# utils/species_identifier.py
from PIL import Image
import requests
from io import BytesIO
import pandas as pd

SPECIES_KNOWLEDGE = {
    "butterfly": {
        "scientific_name": "Kallima inachus",
        "category": "Insect",
        "status": "Least Concern",
        "description": "The orange oakleaf butterfly is known for its remarkable camouflage resembling a dead leaf when wings are closed."
    },
    "pigeon": {
        "scientific_name": "Columba livia",
        "category": "Bird",
        "status": "Least Concern",
        "description": "Common urban bird with gray plumage, iridescent neck feathers, and a distinctive cooing call."
    },
    "monkey": {
        "scientific_name": "Macaca mulatta",
        "category": "Mammal",
        "status": "Least Concern",
        "description": "The rhesus macaque is a social primate with a wide distribution across Asia."
    },
    "leopard": {
        "scientific_name": "Panthera pardus",
        "category": "Mammal",
        "status": "Vulnerable",
        "description": "Powerful big cat with distinctive rosette patterns, excellent climbers and swimmers."
    },
    "porcupine": {
        "scientific_name": "Hystrix indica",
        "category": "Mammal",
        "status": "Least Concern",
        "description": "Large rodent with sharp quills for defense, primarily nocturnal and herbivorous."
    }
}

def identify_species(image_file):
    """Mock species identification - in a real system this would use ML"""
    filename = image_file.name.lower()
    for species in SPECIES_KNOWLEDGE:
        if species in filename:
            info = SPECIES_KNOWLEDGE[species]
            return (
                f"Identified: {species.title()} ({info['scientific_name']})\n"
                f"Category: {info['category']}\n"
                f"Conservation Status: {info['status']}\n"
                f"Description: {info['description']}"
            )
    return "Species could not be automatically identified. Please provide details manually."