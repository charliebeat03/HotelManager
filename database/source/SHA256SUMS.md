# Manifiesto SHA-256 de la fuente SQL original

Origen: `HotelManager_Diseno_Base_Datos.zip`, adjuntado por el responsable del proyecto el 2026-12-05. Los hashes se calcularon sobre los bytes originales de cada archivo antes de empaquetarlos.

| Archivo | Bytes | SHA-256 |
|---|---:|---|
| hotelmanager.sql | 60555 | `1c45e4aed93ce36b9452ebb3ee4ce73a0589522811e1cf517be7d111c5876aea` |
| datos_prueba.sql | 22669 | `2d548eea3868da70ba8cd3403293799e1e143b2a0017158966081cac99957283` |
| consultas_prueba.sql | 5277 | `1d72da26b02bc8fb989bcbcce23ae629e543b689ac491d9a92b0cf7afabee7cc` |
| pruebas_restricciones.sql | 6812 | `2d97b98fce8f45623ffd328dcaab18db131e793be18f19d0095cabf7e10903c0` |
| README.md | 3742 | `5a6244dfc500afe98ca74204c2d7f351f045b0f992eefa88e869579da6ff8f5c` |
| Checklist_Validacion.md | 2445 | `67a72bd685942b759785668e766b9c72be2b2ac13f98474e3c1a37d7aac0a28d` |

Después de restaurar los archivos, ejecutar:

```bash
sha256sum database/source/restored/*
```

Los seis resultados deben coincidir con esta tabla. La integridad del paquete no demuestra que el SQL sea correcto ni que se haya ejecutado en PostgreSQL.
