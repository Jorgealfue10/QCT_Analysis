import os
import glob
import re


CHANNELS = ("CA+B", "AB+C", "A+B+C")

NUMBER_PATTERN = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][-+]?\d+)?"
CHANNEL_PATTERN = "|".join(re.escape(channel) for channel in CHANNELS)


def extract_channel_cross_sections(filepath):
    cross_sections = {channel: None for channel in CHANNELS}

    channel_regex = re.compile(
        rf"^\s*({CHANNEL_PATTERN})\s+cross section"
    )
    value_regex = re.compile(
        rf"\(Angs\^2\)\s*=\s*({NUMBER_PATTERN})"
    )

    current_channel = None

    with open(filepath, "r") as f:
        for line in f:
            channel_match = channel_regex.search(line)

            if channel_match:
                current_channel = channel_match.group(1)

            value_match = value_regex.search(line)

            if current_channel is not None and value_match:
                cross_sections[current_channel] = float(value_match.group(1))
                current_channel = None

    return cross_sections


def process_energy_folder(energy_folder, results):
    try:
        energy_value = float(os.path.basename(energy_folder)[1:])
    except ValueError:
        return

    filepath = os.path.join(energy_folder, "cs_analysis.dat")

    if os.path.isfile(filepath):
        cross_sections = extract_channel_cross_sections(filepath)
        results.append((energy_value, cross_sections))


def main():
    results = []

    for energy_folder in glob.glob("E*"):
        if os.path.isdir(energy_folder):
            process_energy_folder(energy_folder, results)

    if not results:
        return

    with open("sigma_by_channel.dat", "w") as f:
        f.write("# Energy(eV) CA+B AB+C A+B+C\n")

        for energy, cross_sections in sorted(results):
            values = [
                cross_sections[channel]
                if cross_sections[channel] is not None
                else float("nan")
                for channel in CHANNELS
            ]

            f.write(
                f"{energy:.5f} "
                f"{values[0]:.8e} "
                f"{values[1]:.8e} "
                f"{values[2]:.8e}\n"
            )


if __name__ == "__main__":
    main()