# Narihualá — planta interpretativa v0.2

> Registro histórico de la v0.2. La v0.3 retira las escalinatas esquemáticas y omite las rampas documentadas porque no hay una planimetría pública que establezca su trazado.

Fecha: 29 de octubre de 2026.
Estado: **preview interpretativo; no es un plano arqueológico ni un cierre de cotas**.
Modelo: `narihuala_highpoly_v0.2.blend`.

## Base de la interpretación

- **Montículo este:** visible en la ortofoto SIGRID 2018 (3,8 cm) y el DTM (0,19 m). Se modelan tres plataformas y una terraza superior.
- **Capilla republicana:** visible en la cima; va en capa `later`, desactivada por defecto.
- **Montículo oeste:** cubierto por el museo; se infiere a partir de Mincetur 364, RVM 2023 y Fernández Villegas 1990.
- **Plaza de 60 × 40 m:** inferida; no tiene borde arqueológico legible en la ortofoto.
- **Accesos, corredores y tres hileras de muros:** inferidos a partir de las descripciones; las rampas documentadas no se modelan y se sustituyen por escalinatas apoyadas. No se presentan como planta medida.
- **Sectorización I–III:** no se asigna porque RVM y Mincetur no coinciden.

## Tabla

| Elemento | Estado | Fuente | Modelo |
|---|---|---|---|
| Montículo este | Visible | SIGRID 2018 | Tres plataformas, terraza superior |
| Capilla | Visible, posterior | SIGRID / Mincetur | Capa `later`, oculta |
| Montículo oeste | Inferido | Mincetur / RVM / Persée | Dos plataformas, más bajo |
| Plaza 60 × 40 m | Inferido | Mincetur 364 | Losa y muros bajos |
| Accesos y corredores | Inferido | Mincetur / RVM | Escalinatas y tres muros paralelos; rampas no modeladas |
| Altura de base / cima | Medida | DTM SIGRID | ~24 m / ~42,7 m |
| Techos y recintos interiores | No conservado | — | No modelados |

## Cotas de referencia

- Base del terreno: ~24 m.
- Cima del montículo este: ~42,7 m.
- Diferencia: ~19 m.
- El “40 m” de las fichas se refiere a la altura sobre el valle, no a un edificio de 40 m.

## Límites

- No se copió la ortofoto ni se usaron imágenes oficiales.
- No hay plano arqueológico de sectores; el montículo oeste y la plaza son inferencias.
- No se reconstruyen techos, alturas originales ni recintos interiores.
- El modelo no debe presentarse como reconstrucción final ni como cierre del estándar.
