import subprocess
from pathlib import Path
import math
import matplotlib.pyplot as plt
import time

# SDK setup
sdk = Path.home() / "projects/lidar/rplidar_sdk/output/Linux/Release/ultra_simple"
command = ["stdbuf", "-oL", str(sdk), "--channel", "--serial", "/dev/ttyUSB0", "460800"]

# ploting lists
xs, ys = [], []

# use Popen instead of run, to read the process continously
with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as lidar_process:
	# constants 
	started = False
	last_s = None 
	
	# Setting up the plot
	plt.ion()
	fig, ax = plt.subplots()
	cloud = ax.scatter([], [], s=3)
	ax.set_xlim(-6, 6)
	ax.set_ylim(-6, 6)
	ax.set_aspect("equal")
	plt.show()

	for line in lidar_process.stdout:
		parts = line.split()
		if parts[0] == "S": 
			now = time.monotonic()
			if last_s is not None:
				hz = 1 / (now - last_s)
				ax.set_title(f"LiDAR scan rate: {hz:.1f} hz")
			if started and xs:
				cloud.set_offsets(list(zip(xs, ys)))
				plt.pause(0.01)
				xs.clear()
				ys.clear()
			if not plt.fignum_exists(fig.number):	
				lidar_process.terminate()
				break

			started = True
			last_s = now	

		if "theta:" not in parts:
			continue

		angle = float(parts[parts.index("theta:") + 1])
		distance = float(parts[parts.index("Dist:") + 1])
		quality = float(parts[parts.index("Q:") + 1])
		
		radians = math.radians(angle)
		xs.append(distance * math.sin(radians) / 1000)
		ys.append(distance * math.cos(radians) / 1000)

		current_time = time.time()
		#print the data here
		print(f"{angle} degrees, {distance} mm, quality={quality}")

