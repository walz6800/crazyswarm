import argparse
try:
	import Tkinter
except ImportError:
	import tkinter as Tkinter
import yaml
import os
import subprocess
import re
import time
import threading

if __name__ == '__main__':
	parser = argparse.ArgumentParser()
	parser.add_argument(
		"--configpath",
		type=str,
		default=os.path.join(os.path.dirname(os.path.realpath(__file__)), "../launch/"),
		help="Path to the configuration *.yaml files")
	parser.add_argument(
		"--stm32Fw",
		type=str,
		default=os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../crazyflie-firmware/cf2.bin"),
		help="Path to cf2.bin")
	parser.add_argument(
		"--nrf51Fw",
		type=str,
		default=os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../crazyflie2-nrf-firmware/cf2_nrf.bin"),
		help="Path to cf2_nrf.bin")
	args = parser.parse_args()

	if not os.path.exists(os.path.join(args.configpath, "allCrazyflies.yaml")) or \
		not os.path.exists(os.path.join(args.configpath, "crazyflieTypes.yaml")) or \
		not os.path.exists(os.path.join(args.configpath, "crazyflies.yaml")):
		print("ERROR: Could not find all yaml configuration files in configpath ({}).".format(args.configpath))
		exit()

	if not os.path.exists(args.stm32Fw):
		print("WARNING: Could not find STM32 firmware ({}).".format(args.stm32Fw))

	if not os.path.exists(args.nrf51Fw):
		print("WARNING: Could not find NRF51 firmware ({}).".format(args.nrf51Fw))

	# read a yaml file
	def read_by_id(path):
		by_id = {}
		with open(path, 'r') as ymlfile:
			root = yaml.load(ymlfile, Loader=yaml.SafeLoader)
			for node in root["crazyflies"]:
				id = int(node["id"])
				by_id[id] = node
		return by_id

	def selected_cfs():
		nodes = [node for id, node in allCrazyflies.items() if widgets[id].checked.get()]
		return nodes

	def save():
		nodes = selected_cfs()
		with open(os.path.join(args.configpath, "crazyflies.yaml"), 'w') as outfile:
			yaml.dump({"crazyflies": nodes}, outfile)

	allCrazyflies = read_by_id(os.path.join(args.configpath, "allCrazyflies.yaml"))
	enabled = read_by_id(os.path.join(args.configpath, "crazyflies.yaml")).keys()
	with open(os.path.join(args.configpath, "crazyflieTypes.yaml"), 'r') as ymlfile:
		data = yaml.load(ymlfile, Loader=yaml.SafeLoader)
		cfTypes = data["crazyflieTypes"]

	# ====================== 优化点 1：拉大飞机间隔 ======================
	# 原 120 → 现 240，间距扩大一倍
	positions = [node["initialPosition"] for node in allCrazyflies.values()]
	DOWN_DIR = [-1, 0]
	RIGHT_DIR = [0, -1]
	def dot(a, b):
		return a[0] * b[0] + a[1] * b[1]
	SPACER = 320  # 飞机间隔：数值越大越远
	pixel_x = [SPACER * dot(pos, RIGHT_DIR) for pos in positions]
	pixel_y = [SPACER * dot(pos, DOWN_DIR) for pos in positions]
	xmin, ymin = min(pixel_x), min(pixel_y)
	xmax, ymax = max(pixel_x), max(pixel_y)

	# construct the main window
	top = Tkinter.Tk()
	top.title('Crazyflie Chooser - Optimized')

	# ====================== 优化点 2：窗口自适应 + 更大 ======================
	# 加大边距，窗口自动更宽敞
	WINDOW_PADDING = 80
	width = xmax - xmin + WINDOW_PADDING
	height = ymax - ymin + WINDOW_PADDING
	frame = Tkinter.Frame(top, width=width, height=height)

	# 设置窗口最小尺寸，防止缩太小
	top.minsize(width=640, height=320)

	class CFWidget(Tkinter.Frame):
		def __init__(self, parent, name):
			Tkinter.Frame.__init__(self, parent)
			self.checked = Tkinter.BooleanVar()
			# 加大勾选框大小，更易点击
			checkbox = Tkinter.Checkbutton(self, variable=self.checked, command=save,
				padx=2, pady=2)
			checkbox.grid(row=0, column=0, sticky='E')
			nameLabel = Tkinter.Label(self, text=name, padx=2, pady=2, font=("Arial", 10))
			nameLabel.grid(row=0, column=1, sticky='W')
			self.batteryLabel = Tkinter.Label(self, text="", fg="#999999", padx=2, pady=1)
			self.batteryLabel.grid(row=1, column=0, columnspan=2, sticky='E')
			self.versionLabel = Tkinter.Label(self, text="", fg="#999999", padx=2, pady=1)
			self.versionLabel.grid(row=2, column=0, columnspan=2, sticky='E')

	# construct all the checkboxes
	widgets = {}
	for (id, node), x, y in zip(allCrazyflies.items(), pixel_x, pixel_y):
		w = CFWidget(frame, str(id))
		w.place(x = x - xmin, y = y - ymin)
		w.checked.set(id in enabled)
		widgets[id] = w

	# dragging functionality
	drag_start = None
	drag_startstate = None

	def minmax(a, b):
		return min(a, b), max(a, b)

	def mouseDown(event):
		global drag_start, drag_startstate
		drag_start = (event.x_root, event.y_root)
		drag_startstate = [cf.checked.get() for cf in widgets.values()]

	def mouseUp(event):
		save()

	def drag(event, select):
		x, y = event.x_root, event.y_root
		dragx0, dragx1 = minmax(drag_start[0], x)
		dragy0, dragy1 = minmax(drag_start[1], y)

		def dragcontains(widget):
			x0 = widget.winfo_rootx()
			y0 = widget.winfo_rooty()
			x1 = x0 + widget.winfo_width()
			y1 = y0 + widget.winfo_height()
			return not (x0 > dragx1 or x1 < dragx0 or y0 > dragy1 or y1 < dragy0)

		for initial, cf in zip(drag_startstate, widgets.values()):
			if dragcontains(cf):
				cf.checked.set(select)
			else:
				cf.checked.set(initial)

	top.bind('<ButtonPress-1>', mouseDown)
	top.bind('<ButtonPress-3>', mouseDown)
	top.bind('<B1-Motion>', lambda event: drag(event, True))
	top.bind('<B3-Motion>', lambda event: drag(event, False))
	top.bind('<ButtonRelease-1>', mouseUp)
	top.bind('<ButtonRelease-3>', mouseUp)

	# buttons for clearing/filling all checkboxes
	def clear():
		for box in widgets.values():
			box.checked.set(False)
		save()

	def fill():
		for box in widgets.values():
			box.checked.set(True)
		save()

	def mkbutton(parent, name, command):
		button = Tkinter.Button(parent, text=name, command=command, padx=5, pady=3)
		button.pack(side='left')

	buttons = Tkinter.Frame(top)
	mkbutton(buttons, "Clear", clear)
	mkbutton(buttons, "Fill", fill)

	# construct bottom buttons for utility scripts
	def sysOff():
		nodes = selected_cfs()
		for crazyflie in nodes:
			id = "{0:02X}".format(crazyflie["id"])
			uri = "radio://0/{}/2M/E7E7E7E7{}".format(crazyflie["channel"], id)
			subprocess.call(["rosrun crazyflie_tools reboot --uri " + uri + " --mode sysoff"], shell=True)

	def reboot():
		nodes = selected_cfs()
		for crazyflie in nodes:
			id = "{0:02X}".format(crazyflie["id"])
			uri = "radio://0/{}/2M/E7E7E7E7{}".format(crazyflie["channel"], id)
			print(crazyflie["id"])
			subprocess.call(["rosrun crazyflie_tools reboot --uri " + uri], shell=True)

	def flashSTM():
		nodes = selected_cfs()
		for crazyflie in nodes:
			id = "{0:02X}".format(crazyflie["id"])
			uri = "radio://0/{}/2M/E7E7E7E7{}".format(crazyflie["channel"], id)
			print("Flash STM32 FW to {}".format(uri))
			subprocess.call(["rosrun crazyflie_tools flash --uri " + uri + " --target stm32 --filename " + args.stm32Fw], shell=True)

	def flashNRF():
		nodes = selected_cfs()
		for crazyflie in nodes:
			id = "{0:02X}".format(crazyflie["id"])
			uri = "radio://0/{}/2M/E7E7E7E7{}".format(crazyflie["channel"], id)
			print("Flash NRF51 FW to {}".format(uri))
			subprocess.call(["rosrun crazyflie_tools flash --uri " + uri + " --target nrf51 --filename " + args.nrf51Fw], shell=True)

	def checkBattery():
		# reset color
		for id, w in widgets.items():
			w.batteryLabel.config(foreground='#999999')

		# query each CF
		nodes = selected_cfs()
		for crazyflie in nodes:
			id = "{0:02X}".format(crazyflie["id"])
			uri = "radio://0/{}/2M/E7E7E7E7{}".format(crazyflie["channel"], id)
			cfType = crazyflie["type"]
			bigQuad = cfTypes[cfType]["bigQuad"]
			
			try:
				if not bigQuad:
					voltage = subprocess.check_output(["rosrun crazyflie_tools battery --uri " + uri], shell=True)
				else:
					voltage = subprocess.check_output(["rosrun crazyflie_tools battery --uri " + uri + " --external 1"], shell=True)
			except subprocess.CalledProcessError:
				voltage = None

			color = '#000000'
			if voltage is not None:
				voltage = float(voltage)
				if voltage < cfTypes[cfType]["batteryVoltageWarning"]:
					color = '#FF8800'
				if voltage < cfTypes[cfType]["batteryVoltateCritical"]:
					color = '#FF0000'
				widgetText = "{:.2f} v".format(voltage)
			else:
				widgetText = "Err"

			widgets[crazyflie["id"]].batteryLabel.config(foreground=color, text=widgetText)

	scriptButtons = Tkinter.Frame(top)
	mkbutton(scriptButtons, "battery", checkBattery)
	mkbutton(scriptButtons, "sysOff", sysOff)
	mkbutton(scriptButtons, "reboot", reboot)
	mkbutton(scriptButtons, "flash (STM)", flashSTM)
	mkbutton(scriptButtons, "flash (NRF)", flashNRF)

	# background thread
	def checkBatteryLoop():
		while True:
			checkBattery()
			time.sleep(10.0)

	# buttons layout
	buttons.pack(pady=5)
	frame.pack(padx=20, pady=20, fill=Tkinter.BOTH, expand=True)  # 自适应填充
	scriptButtons.pack(pady=5)

	top.mainloop()
