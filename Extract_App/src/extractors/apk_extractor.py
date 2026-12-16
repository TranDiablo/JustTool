import os
import shutil
from androguard.core.bytecodes.apk import APK
from androguard.core.bytecodes.dvm import DalvikVMFormat
from androguard.core.analysis.analysis import Analysis
from tqdm import tqdm

from utils.logger import setup_logger

class APKExtractor:
    def __init__(self, apk_path, output_dir):
        self.apk_path = apk_path
        self.output_dir = output_dir
        self.logger = setup_logger()
        
        # Tạo thư mục output nếu chưa tồn tại
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        # Load APK
        self.logger.info(f"Đang phân tích file APK: {apk_path}")
        self.apk = APK(apk_path)
        self.dvm = DalvikVMFormat(self.apk.get_dex())
        self.analysis = Analysis(self.dvm)

    def extract_all(self):
        """Trích xuất tất cả dữ liệu từ APK"""
        self.extract_basic_info()
        self.extract_resources()
        self.extract_smali()
        self.extract_manifest()
        self.extract_assets()

    def extract_basic_info(self):
        """Trích xuất thông tin cơ bản của ứng dụng"""
        self.logger.info("Đang trích xuất thông tin cơ bản...")
        info = {
            'package_name': self.apk.get_package(),
            'version_name': self.apk.get_androidversion_name(),
            'version_code': self.apk.get_androidversion_code(),
            'min_sdk': self.apk.get_min_sdk_version(),
            'target_sdk': self.apk.get_target_sdk_version(),
            'permissions': self.apk.get_permissions(),
        }
        
        output_file = os.path.join(self.output_dir, 'basic_info.txt')
        with open(output_file, 'w', encoding='utf-8') as f:
            for key, value in info.items():
                f.write(f"{key}: {value}\n")
        
        self.logger.info(f"Đã lưu thông tin cơ bản vào: {output_file}")

    def extract_resources(self):
        """Trích xuất các file resources"""
        self.logger.info("Đang trích xuất resources...")
        res_dir = os.path.join(self.output_dir, 'resources')
        if not os.path.exists(res_dir):
            os.makedirs(res_dir)
            
        for resource in tqdm(self.apk.get_files(), desc="Trích xuất resources"):
            if resource.startswith('res/'):
                output_path = os.path.join(res_dir, resource)
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, 'wb') as f:
                    f.write(self.apk.get_file(resource))

    def extract_smali(self):
        """Trích xuất mã nguồn Smali"""
        self.logger.info("Đang trích xuất mã nguồn Smali...")
        smali_dir = os.path.join(self.output_dir, 'smali')
        if not os.path.exists(smali_dir):
            os.makedirs(smali_dir)
            
        for class_name in tqdm(self.dvm.get_classes(), desc="Trích xuất Smali"):
            output_path = os.path.join(smali_dir, f"{class_name.get_name().replace('/', os.sep)}.smali")
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(class_name.get_source())

    def extract_manifest(self):
        """Trích xuất AndroidManifest.xml"""
        self.logger.info("Đang trích xuất AndroidManifest.xml...")
        manifest = self.apk.get_android_manifest_xml()
        output_file = os.path.join(self.output_dir, 'AndroidManifest.xml')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(manifest)
        self.logger.info(f"Đã lưu AndroidManifest.xml vào: {output_file}")

    def extract_assets(self):
        """Trích xuất các file assets"""
        self.logger.info("Đang trích xuất assets...")
        assets_dir = os.path.join(self.output_dir, 'assets')
        if not os.path.exists(assets_dir):
            os.makedirs(assets_dir)
            
        for asset in tqdm(self.apk.get_files(), desc="Trích xuất assets"):
            if asset.startswith('assets/'):
                output_path = os.path.join(assets_dir, asset.replace('assets/', ''))
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, 'wb') as f:
                    f.write(self.apk.get_file(asset)) 