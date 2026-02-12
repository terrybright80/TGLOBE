import numpy as np
from geopy.distance import geodesic
from typing import List, Dict
from .models import Load, Transporter, Match

class MatchingEngine:
    
    def __init__(self):
        self.weights = {
            'distance': 0.4,
            'capacity': 0.2,
            'rating': 0.2,
            'availability': 0.2
        }
    
    def find_matches(self, load: Load, limit: int = 10) -> List[Dict]:
        """
        Find best transporters for a given load
        In production, this would query a database of available transporters
        """
        # Mock transporters - replace with DB query
        mock_transporters = self._get_available_transporters()
        
        scores = []
        for transporter in mock_transporters:
            score = self._calculate_match_score(load, transporter)
            if score > 50:  # Minimum threshold
                match = Match(
                    load_id=load.id,
                    transporter_id=transporter.id,
                    distance=self._calculate_distance(
                        load.pickup_location,
                        transporter.current_location
                    ),
                    estimated_price=self._estimate_price(load, transporter),
                    estimated_time=self._estimate_time(load, transporter),
                    score=score
                )
                scores.append(match.dict())
        
        # Sort by score descending and return top matches
        scores.sort(key=lambda x: x['score'], reverse=True)
        return scores[:limit]
    
    def _calculate_match_score(self, load: Load, transporter: Transporter) -> float:
        """Calculate matching score between 0-100"""
        
        # Distance score (closer = higher score)
        distance = self._calculate_distance(
            load.pickup_location,
            transporter.current_location
        )
        distance_score = max(0, 100 - (distance / 1000))  # 0-100
        
        # Capacity score
        capacity_score = min(100, (transporter.vehicle_capacity / load.weight) * 100)
        
        # Rating score
        rating_score = transporter.rating * 20  # 0-5 rating -> 0-100 score
        
        # Availability score
        availability_score = 100 if transporter.is_available else 0
        
        # Weighted average
        final_score = (
            self.weights['distance'] * distance_score +
            self.weights['capacity'] * capacity_score +
            self.weights['rating'] * rating_score +
            self.weights['availability'] * availability_score
        )
        
        return round(final_score, 2)
    
    def _calculate_distance(self, loc1: dict, loc2: dict) -> float:
        """Calculate distance in kilometers"""
        point1 = (loc1['latitude'], loc1['longitude'])
        point2 = (loc2['latitude'], loc2['longitude'])
        return geodesic(point1, point2).kilometers
    
    def _estimate_price(self, load: Load, transporter: Transporter) -> float:
        """Estimate price based on distance, weight, and load type"""
        base_rate = 100  # NGN per km
        distance = self._calculate_distance(
            load.pickup_location,
            load.dropoff_location
        )
        
        # Weight multiplier
        weight_multiplier = 1 + (load.weight / 1000)
        
        # Load type multiplier
        type_multipliers = {
            'perishable': 1.5,
            'fragile': 1.3,
            'hazardous': 2.0,
            'heavy': 1.8,
            'general': 1.0
        }
        
        multiplier = type_multipliers.get(load.load_type.value, 1.0)
        
        estimated_price = base_rate * distance * weight_multiplier * multiplier
        return round(estimated_price, 2)
    
    def _estimate_time(self, load: Load, transporter: Transporter) -> int:
        """Estimate time in minutes"""
        distance = self._calculate_distance(
            load.pickup_location,
            load.dropoff_location
        )
        avg_speed = 40  # km/h in Port Harcourt traffic
        estimated_hours = distance / avg_speed
        return int(estimated_hours * 60)
    
    def _get_available_transporters(self) -> List[Transporter]:
        """Mock method - replace with actual DB query"""
        return [
            Transporter(
                id="t1",
                name="John Driver",
                current_location={"latitude": 4.8156, "longitude": 7.0498},
                vehicle_type="truck",
                vehicle_capacity=5000,
                rating=4.8,
                is_available=True,
                completed_trips=150
            ),
            Transporter(
                id="t2",
                name="Musa Transport",
                current_location={"latitude": 4.8242, "longitude": 7.0333},
                vehicle_type="van",
                vehicle_capacity=2000,
                rating=4.5,
                is_available=True,
                completed_trips=89
            ),
            Transporter(
                id="t3",
                name="Chidi Logistics",
                current_location={"latitude": 4.8078, "longitude": 7.0432},
                vehicle_type="truck",
                vehicle_capacity=8000,
                rating=4.9,
                is_available=False,
                completed_trips=230
            ),
        ]