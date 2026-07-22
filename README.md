# Professional Fritzing Components Library

An open-source collection of Fritzing components for documenting professional instrumentation, data loggers, environmental sensors, power systems, communication equipment, and field devices.

This library is intended primarily for **wiring and connection documentation**. Some parts represent external field equipment and may not include a PCB footprint or simulation model.

## Included Components

| Category | Component | Manufacturer | Official Page |
|---|---|---|---|
| Data Logger | CR1000X | Campbell Scientific | [Manufacturer page](https://help.campbellsci.com/CR1000X/Content/Home.htm) |
| Soil Sensor | TEROS 10 | METER Group | [Manufacturer page](https://metergroup.com/products/teros-10/) |
| Soil Sensor | TEROS 11 | METER Group | [Manufacturer page](https://metergroup.com/products/teros-11/) |
| Power Supply | 12 V 7 Ah Battery | Generic | No specific manufacturer |
| Power Supply | 12 V 5 Ah Battery | Generic | No specific manufacturer |

## Requirements

- Fritzing `1.0.7` or later
- Python 3, only when building the library from source

## Install the Library in Fritzing

1. Download the latest library file from the `releases/` directory:

   ```text
   Professional_Fritzing_Components_Library_v1.1.0.fzbz
   ```

2. Open Fritzing.

3. Select **File → Open** and choose the `.fzbz` file.

4. The library will appear as a new bin in the **Parts** panel.

5. Save the imported bin when Fritzing prompts you to do so.

Menu names may vary slightly between Fritzing versions.

## Build the Library and Add Components

Each component must be stored inside the following directory:

```text
components/
```

After creating or modifying a component, add it to the main configuration file:

```text
library/library.json
```

to include it in the complete library.

Then, from the repository root directory, verify that Python is installed and run the build process:

```powershell
python scripts\build_all.py
```

Note: You can check if Python is installed first.

```powershell
python --version
```

The process automatically performs the following tasks:

1. Validates the `.fzp` and `.svg` source files.
2. Checks connectors and terminals.
3. Generates the individual `.fzpz` packages.
4. Updates the component catalog.
5. Builds the complete `.fzbz` library.
6. Generates the SHA-256 checksums.
7. Validates the final output files.

Generated files are stored in:

```text
releases/
```

Do not edit files inside `releases/` manually, because they are replaced every time the build process runs. Always make changes to the source files inside `components/`.

## Repository Contents

```text
assets/          General library assets and icons
components/      Source files for each Fritzing component
library/         Main library configuration and generated bin source
releases/        Installable .fzbz and .fzpz packages
scripts/         Validation and build scripts
templates/       Base template for new components
```

## Scope and Disclaimer

This project is intended for technical documentation and wiring diagrams. It does not guarantee electrical compatibility and does not replace the manufacturer's official documentation.

Always verify terminal assignments, supply voltages, signal types, polarity, and wiring requirements before connecting real equipment.

Product names, trademarks, logos, manuals, photographs, and technical documentation belong to their respective owners. Their inclusion is for identification and documentation purposes only.

## License

The original source code and documentation in this repository are distributed under the MIT License.

Third-party trademarks, logos, product names, photographs, manuals, technical drawings, and other manufacturer-owned materials are not covered by the MIT License.
