class LogisticsAgent:
    """Surveille la chaîne du froid et le transport """
    def check_transport(self, truck_temp):
        # Déclenche une alerte en cas d'anomalie de température [cite: 103]
        if truck_temp > 5: 
            return "ALERT: Temperature Deviation"
        return "TRANSPORT_STABLE"