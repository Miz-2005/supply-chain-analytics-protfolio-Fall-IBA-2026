# BOM and assumptions

Milestone 4 **reuses** `BOM_UREA50_V1` v1.0 from Milestone 2. No replacement physical BOM is created. The base physical configuration contains bulk prilled urea, laminated printed PP woven packaging and stitching thread; the PE liner is an optional alternate.

Natural gas, conditioner, utilities, catalysts, treatment chemicals, lubricants, services and spares are procurement/process/MRO records linked separately. This prevents machines/services from being counted as physical ingredients. See `00_BOM/approved_bom/`, `process_input_links.csv` and `equipment_material_links.csv`.

Key transactional assumptions (supplier lead times, prices, FX paths, defects, payment terms, approval limits and sourcing rules) are synthetic teaching inputs generated with seed 42.
