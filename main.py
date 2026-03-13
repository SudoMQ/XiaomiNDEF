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
    # 1. 解析预定义的 BYTES_DATA，得到 MiConnectData 对象
    mi_connect_data = MiConnectData.parse(BYTES_DATA)
    # 打印解析出的 MiConnectData 对象（仅用于查看结构，不可直接烧录）
    print(mi_connect_data)

    # 2. 从解析出的数据中获取 NFC 协议类型（例如 Handoff、V1NfcProtocol 等）
    nfc_protocol = mi_connect_data.get_nfc_protocol()
    # 打印协议类型（仅用于了解协议，不可直接烧录）
    print(nfc_protocol)

    # 3. 将 MiConnectData 转换为 XiaomiNfcPayload 对象
    #    这是协议数据单元，包含协议类型和应用数据
    nfc_payload = mi_connect_data.to_xiaomi_nfc_payload(nfc_protocol)
    # 打印负载信息（仅用于查看，不可直接烧录）
    print(nfc_payload)

    # 4. 打印手动创建的 NEW_DATA 对象本身
    # 打印 NfcTagAppData 对象（仅用于查看结构，不可直接烧录）
    print(NEW_DATA)

    # 5. 将 NEW_DATA 编码为十六进制字符串并打印
    #    这是纯应用数据的编码，不包含外层协议头
    # 注意：此数据缺少小米协议头和NDEF封装，不能直接写入NFC标签
    print(NEW_DATA.encode().hex())

    # 6. 将 NEW_DATA 封装成完整的 MiConnectData 并输出十六进制
    #    通过 XiaomiNfcPayload 包裹，协议类型使用 V1NfcProtocol
    # 此数据已包含完整的小米协议结构，可直接写入NFC标签
    print(
        MiConnectData.from_nfc_payload(
            XiaomiNfcPayload(
                major_version=1,                # 主版本
                minor_version=0,                # 次版本
                id_hash=None,                    # ID哈希（无）
                protocol=V1NfcProtocol,          # 使用 V1 协议
                appData=NEW_DATA                  # 应用数据
            )
        ).to_bytes().hex()                       # 转换为字节并输出十六进制
    )

    # 7. 使用 xiaomi.new_handoff_screen_mirror 生成一碰传屏幕镜像数据（启用 Lyra）
    #    设备类型为 PC，蓝牙MAC设为全0（示例），enable_lyra=True 启用增强连接
    # 此数据是完整的一碰传 NFC 消息（启用 Lyra），可直接写入标签
    print(MiConnectData.from_nfc_payload(
        xiaomi.new_handoff_screen_mirror(
            device_type=handoff.DeviceType.PC,
            bluetooth_mac="00:00:00:00:00:00",
            enable_lyra=True
        )[1]  # 函数返回 (协议类型, 应用数据)，这里取第二个元素作为应用数据
    ).to_bytes().hex())

    # 8. 同上，但禁用 Lyra 协议，使用基础连接
    # 此数据是完整的一碰传 NFC 消息（禁用 Lyra），可直接写入标签
    print(MiConnectData.from_nfc_payload(
        xiaomi.new_handoff_screen_mirror(
            device_type=handoff.DeviceType.PC,
            bluetooth_mac="00:00:00:00:00:00",
            enable_lyra=False
        )[1]
    ).to_bytes().hex())


# 如果当前脚本是直接运行的，则执行 main 函数
if __name__ == "__main__":
    main()