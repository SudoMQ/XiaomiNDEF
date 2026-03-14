import tkinter as tk
from tkinter import ttk, messagebox

# 导入小米NDEF处理库
from xiaomi_ndef import *
from xiaomi_ndef import xiaomi, handoff


def generate_handoff_data(mac: str, enable_lyra: bool, device_type_enum) -> str:
    """
    调用库函数生成一碰传数据，并返回十六进制字符串
    """
    try:
        # new_handoff_screen_mirror 返回元组，第二个元素是 XiaomiNfcPayload
        payload = xiaomi.new_handoff_screen_mirror(
            device_type=device_type_enum,
            bluetooth_mac=mac,
            enable_lyra=enable_lyra
        )[1]
        mi_data = MiConnectData.from_nfc_payload(payload)
        return mi_data.to_bytes().hex()
    except Exception as e:
        messagebox.showerror("错误", f"生成失败: {e}")
        return None


def on_generate():
    """生成按钮的回调函数"""
    mac = mac_entry.get().strip()
    # 简单的MAC地址格式校验（可根据需要加强）
    if not mac or len(mac.split(':')) != 6:
        messagebox.showwarning("警告", "MAC地址格式应为 00:00:00:00:00:00")
        return

    enable_lyra = lyra_var.get()
    device_type_name = device_type_combo.get()
    if not device_type_name:
        messagebox.showwarning("警告", "请选择设备类型")
        return

    device_type_enum = device_type_map[device_type_name]
    hex_str = generate_handoff_data(mac, enable_lyra, device_type_enum)
    if hex_str:
        result_text.delete(1.0, tk.END)
        result_text.insert(tk.END, hex_str)


def copy_to_clipboard():
    """复制按钮的回调函数"""
    hex_str = result_text.get(1.0, tk.END).strip()
    if hex_str:
        root.clipboard_clear()
        root.clipboard_append(hex_str)
        messagebox.showinfo("成功", "已复制到剪贴板")


# ==================== 构建设备类型映射 ====================
# 从 handoff.DeviceType 枚举中获取所有成员，供下拉列表使用
device_type_map = {member.name: member for member in handoff.DeviceType}
device_type_names = list(device_type_map.keys())

# ==================== 创建主窗口 ====================
root = tk.Tk()
root.title("小米一碰传数据生成器")
root.resizable(False, False)

frame = ttk.Frame(root, padding=10)
frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

# 1. 蓝牙MAC地址输入
ttk.Label(frame, text="蓝牙MAC地址:").grid(row=0, column=0, sticky=tk.W, pady=5)
mac_entry = ttk.Entry(frame, width=20)
mac_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
mac_entry.insert(0, "00:00:00:00:00:00")  # 默认值

# 2. 是否启用Lyra
lyra_var = tk.BooleanVar(value=True)  # 默认勾选
ttk.Checkbutton(frame, text="启用Lyra", variable=lyra_var).grid(
    row=1, column=0, columnspan=2, sticky=tk.W, pady=5
)

# 3. 设备类型下拉框
ttk.Label(frame, text="设备类型:").grid(row=2, column=0, sticky=tk.W, pady=5)
device_type_combo = ttk.Combobox(frame, values=device_type_names, state="readonly")
device_type_combo.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
device_type_combo.set(device_type_names[2])  # 默认选中第一个（通常是PC）

# 4. 生成按钮
generate_btn = ttk.Button(frame, text="生成数据", command=on_generate)
generate_btn.grid(row=3, column=0, columnspan=2, pady=10)

# 5. 结果显示文本框
ttk.Label(frame, text="十六进制数据:").grid(row=4, column=0, sticky=tk.W, pady=5)
result_text = tk.Text(frame, height=5, width=50, wrap=tk.WORD)
result_text.grid(row=5, column=0, columnspan=2, pady=5)

# 6. 复制按钮
copy_btn = ttk.Button(frame, text="复制到剪贴板", command=copy_to_clipboard)
copy_btn.grid(row=6, column=0, columnspan=2, pady=5)

# 让第二列（输入区域）可拉伸
frame.columnconfigure(1, weight=1)

# ==================== 启动GUI ====================
if __name__ == "__main__":
    root.mainloop()