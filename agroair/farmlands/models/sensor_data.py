from djongo import models

class SensorData(models.Model):
    _id = models.CharField(max_length=50, primary_key=True)
    NodeID = models.CharField(max_length=50, null=True)
    UTC = models.CharField(max_length=50, null=True)

    connectivity = models.JSONField()
    payload = models.JSONField()

    queueId = models.CharField(max_length=100, null=True)
    topic = models.CharField(max_length=200, null=True)

    db_name = "mongo"

    class Meta:
        db_table = "node_data"
        verbose_name = "J. Dato del sensor"
        verbose_name_plural = "J. Datos del sensor"

    def __str__(self):
        return f"{self.NodeID} - {self.UTC}"
