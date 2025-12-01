class DatabaseRouter:

    def _get_db_name(self, model):
        if hasattr(model, 'db_name'):
            return getattr(model, 'db_name')
        return 'default'

    def db_for_read(self, model, **hints):
        return self._get_db_name(model)

    def db_for_write(self, model, **hints):
        return self._get_db_name(model)

    def allow_relation(self, obj1, obj2, **hints):
        db1 = self._get_db_name(obj1)
        db2 = self._get_db_name(obj2)
        if db1 == db2:
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        return db == 'default'
