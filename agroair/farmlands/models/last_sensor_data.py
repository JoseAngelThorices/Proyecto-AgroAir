from djongo import models

class LastSensorData(models.Model):
    _id = models.CharField(max_length=50, primary_key=True)
    NodeID = models.CharField(max_length=50, null=True)
    UTC = models.CharField(max_length=100, null=True)
    gateway_id = models.CharField(max_length=50, blank=True, null=True)

    payload = models.JSONField(null=True)

    queueId = models.CharField(max_length=100, blank=True, null=True)
    rssi = models.CharField(max_length=100, blank=True, null=True)
    snr = models.CharField(max_length=100, blank=True, null=True)
    topic = models.CharField(max_length=200, blank=True, null=True)

    db_name = "mongo"

    class Meta:
        db_table = "last_node_data"
        verbose_name = "K. Último dato del sensor"
        verbose_name_plural = "K. Últimos datos del sensor"

    def __str__(self):
        return f"{self.NodeID} - {self.UTC}"
