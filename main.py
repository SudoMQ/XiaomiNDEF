# 导入 xiaomi_ndef 库中的所有内容
# 这是一个用于处理小米设备 NFC 标签数据的库
from xiaomi_ndef import *
# 显式导入 xiaomi 和 handoff 模块，方便调用其中的函数和类型
from xiaomi_ndef import xiaomi, handoff

# 定义一段从 NFC 标签中读取的原始二进制数据（十六进制表示）
# 这段数据代表一个完整的小米互联 NFC 消息，用于后续解析示例
BYTES_DATA = bytes.fromhex(
    "0a4b0801100d2201032a094d492d4e4643544147380f4a3127" +
    "1700000003000e5441475f444953434f564552454465064d49" +
    "52524f52011130303a30303a30303a30303a30303a30306a02" +
    "fa7f"
)

# 手动创建一个新的 NfcTagAppData 对象
# 这是小米 NFC 标签中的应用数据部分，包含设备记录和动作记录
NEW_DATA = tag.NfcTagAppData(
    major_version=1,          # 主版本号
    minor_version=0,          # 次版本号
    write_time=0000000000,    # 写入时间戳（这里用0表示未设置）
    flags=0,                  # 标志位
    records=(                  # 记录元组，包含两条记录
        # 第一条：设备记录，描述一个小米音箱设备
        tag.NfcTagDeviceRecord(
            device_type=tag.DeviceType.MI_SOUND_BOX,  # 设备类型：小米音箱
            flags=0,                                   # 设备标志
            device_number=0,                           # 设备编号
            # 设备的属性映射：这里设置蓝牙MAC地址为 00:00:00:00:00:01
            attributes_map=tag.NfcTagDeviceRecord.new_attributes_map(
                [
                    tag.DeviceAttribute.BLUETOOTH_MAC_ADDRESS.new_pair(b"\x00\x00\x00\x00\x00\x01")
                ]
            )
        ),
        # 第二条：动作记录，定义触碰标签后自动执行的操作
        tag.NfcTagActionRecord(
            action=tag.Action.AUTO,            # 自动执行动作
            condition=tag.Condition.AUTO,      # 自动触发条件
            device_number=0,                    # 关联的设备编号（对应上面的设备记录）
            flags=0,                             # 动作标志
            condition_parameters=None,           # 条件参数（无）
        )
    )
)


def main() -> None:
    """主函数：演示解析和生成小米NFC数据的多种方式"""
    # 打印说明：解析 BYTES_DATA 得到的 MiConnectData 对象（仅用于查看结构，不可直接烧录）
    print("解析 BYTES_DATA 得到的 MiConnectData 对象（仅用于查看结构，不可直接烧录）")
    mi_connect_data = MiConnectData.parse(BYTES_DATA)
    print(mi_connect_data)
    print()

    # 打印说明：从解析数据中获取的 NFC 协议类型（仅用于了解协议，不可直接烧录）
    print("从解析数据中获取的 NFC 协议类型（仅用于了解协议，不可直接烧录）")
    nfc_protocol = mi_connect_data.get_nfc_protocol()
    print(nfc_protocol)
    print()

    # 打印说明：转换得到的 XiaomiNfcPayload 对象（仅用于查看，不可直接烧录）
    print("转换得到的 XiaomiNfcPayload 对象（仅用于查看，不可直接烧录）")
    nfc_payload = mi_connect_data.to_xiaomi_nfc_payload(nfc_protocol)
    print(nfc_payload)
    print()

    # 打印说明：手动创建的 NEW_DATA 对象本身（仅用于查看结构，不可直接烧录）
    print("手动创建的 NEW_DATA 对象本身（仅用于查看结构，不可直接烧录）")
    print(NEW_DATA)
    print()

    # 打印说明：NEW_DATA 编码后的纯应用数据十六进制（缺少协议头，不可直接烧录）
    print("NEW_DATA 编码后的纯应用数据十六进制（缺少协议头，不可直接烧录）")
    print(NEW_DATA.encode().hex())
    print()

    # 打印说明：将 NEW_DATA 封装为完整 MiConnectData 后的十六进制（包含协议头，可直接烧录）
    print("将 NEW_DATA 封装为完整 MiConnectData 后的十六进制（包含协议头，可直接烧录）")
    print(
        MiConnectData.from_nfc_payload(
            XiaomiNfcPayload(
                major_version=1,
                minor_version=0,
                id_hash=None,
                protocol=V1NfcProtocol,
                appData=NEW_DATA
            )
        ).to_bytes().hex()
    )
    print()

    # 打印说明：使用 xiaomi.new_handoff_screen_mirror 生成的一碰传数据（启用 Lyra，完整可烧录）
    print("使用 xiaomi.new_handoff_screen_mirror 生成的一碰传数据（启用 Lyra，完整可烧录）")
    print(MiConnectData.from_nfc_payload(
        xiaomi.new_handoff_screen_mirror(
            device_type=handoff.DeviceType.PC,
            bluetooth_mac="00:00:00:00:00:00",
            enable_lyra=True
        )[1]
    ).to_bytes().hex())
    print()

    # 打印说明：使用 xiaomi.new_handoff_screen_mirror 生成的一碰传数据（禁用 Lyra，完整可烧录）
    print("使用 xiaomi.new_handoff_screen_mirror 生成的一碰传数据（禁用 Lyra，完整可烧录）")
    print(MiConnectData.from_nfc_payload(
        xiaomi.new_handoff_screen_mirror(
            device_type=handoff.DeviceType.PC,
            bluetooth_mac="00:00:00:00:00:00",
            enable_lyra=False
        )[1]
    ).to_bytes().hex())
    print()

if __name__ == "__main__":
    main()