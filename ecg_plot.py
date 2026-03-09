import matplotlib.pyplot as plt
import os

def generate_ecg_graph(file_path, upload_folder):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"ECG file not found: {file_path}")

    data = []
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    # Handle multiple numbers per line
                    numbers = [float(x) for x in line.split()]
                    data.extend(numbers)
                except ValueError as ve:
                    print("Skipping invalid line:", line)
                    continue

    if not data:
        raise ValueError("ECG file has no valid numeric data")

    # Plot ECG
    plt.figure(figsize=(10, 4))
    plt.plot(data, color='blue')
    plt.title("ECG Graph")
    plt.xlabel("Time")
    plt.ylabel("Amplitude")
    plt.tight_layout()

    # Save graph in uploads folder
    graph_filename = 'graph_' + os.path.basename(file_path) + '.png'
    graph_path = os.path.join(upload_folder, graph_filename)
    plt.savefig(graph_path)
    plt.close()

    print("ECG graph saved at:", graph_path)
    return graph_filename  # Return filename only for Flask
