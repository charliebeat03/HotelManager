# Perfiles de agentes especializados

Estos perfiles son instrucciones compactas para crear subagentes en plataformas que admitan delegación. No son procesos ejecutándose por sí mismos. El Project Lead crea cada subagente, le entrega una tarea delimitada y la skill correspondiente.

| Perfil | Archivo | Skill principal |
|---|---|---|
| Project Lead | `project-lead.md` | `hotelmanager-project-lead`, `hotelmanager-domain-rules` |
| Database Engineer | `database-engineer.md` | `hotelmanager-database-engineer`, `hotelmanager-local-runtime-engineer` |
| Backend Engineer | `backend-engineer.md` | `hotelmanager-backend-engineer`, `hotelmanager-validation-engineer` |
| Frontend Engineer | `frontend-engineer.md` | `hotelmanager-frontend-engineer` |
| UI/UX Designer | `uiux-designer.md` | `hotelmanager-ui-ux-designer` |
| QA Engineer | `qa-engineer.md` | `hotelmanager-qa-engineer` |
| Security Engineer | `security-engineer.md` | `hotelmanager-security-engineer` |
| Documentation Engineer | `documentation-engineer.md` | `hotelmanager-documentation-engineer` |

## Delegación segura

- Cada tarea debe indicar objetivo, archivos permitidos, archivos prohibidos, contrato de entrada/salida, pruebas y criterios de aceptación.
- No asignar dos agentes a editar el mismo archivo simultáneamente.
- QA puede revisar código en modo lectura y escribir pruebas en rutas asignadas.
- UI/UX entrega especificaciones al frontend; no implementa ni cambia contratos por su cuenta.
- Database Engineer propone cambios de esquema; Project Lead aprueba el impacto antes de integración.
- Todos entregan un informe breve al Project Lead.
- Si la plataforma no dispone de subagentes, el agente principal aplica los perfiles uno a uno y declara que no hubo ejecución paralela independiente.
