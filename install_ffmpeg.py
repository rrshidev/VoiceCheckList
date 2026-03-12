import os
import urllib.request
import zipfile
import shutil
from pathlib import Path

def install_ffmpeg_windows():
    """Автоматическая установка FFmpeg на Windows"""
    print("🔧 Установка FFmpeg для Windows...")
    
    # Путь установки
    install_dir = Path("C:/ffmpeg")
    temp_zip = "ffmpeg.zip"
    
    try:
        # URL для скачивания FFmpeg (Windows build)
        ffmpeg_url = "https://github.com/BtbN/ffmpeg-builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
        
        print("📥 Скачивание FFmpeg...")
        urllib.request.urlretrieve(ffmpeg_url, temp_zip)
        
        print("📁 Распаковка...")
        with zipfile.ZipFile(temp_zip, 'r') as zip_ref:
            # Находим папку с ffmpeg внутри архива
            ffmpeg_folder = None
            for name in zip_ref.namelist():
                if name.endswith('bin/ffmpeg.exe'):
                    ffmpeg_folder = name.split('/')[0]
                    break
            
            if ffmpeg_folder:
                # Распаковываем только нужные файлы
                for file in zip_ref.namelist():
                    if file.startswith(f"{ffmpeg_folder}/bin/"):
                        # Сохраняем с правильным путем
                        dest_path = install_dir / "bin" / Path(file).name
                        dest_path.parent.mkdir(parents=True, exist_ok=True)
                        with zip_ref.open(file) as source, open(dest_path, "wb") as target:
                            shutil.copyfileobj(source, target)
        
        # Удаляем временный файл
        os.remove(temp_zip)
        
        print(f"✅ FFmpeg установлен в: {install_dir}")
        
        # Добавляем в PATH (требует прав администратора)
        try:
            import winreg
            
            # Получаем текущий PATH
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                              r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment", 
                              0, winreg.KEY_ALL_ACCESS)
            
            current_path = winreg.QueryValueEx(key, "PATH")[0]
            
            # Добавляем FFmpeg в PATH если еще не добавлен
            ffmpeg_path = str(install_dir / "bin")
            if ffmpeg_path not in current_path:
                new_path = current_path + ";" + ffmpeg_path
                winreg.SetValueEx(key, "PATH", 0, winreg.REG_EXPAND_SZ, new_path)
                print("✅ FFmpeg добавлен в системный PATH")
                
                # Обновляем переменные окружения
                import ctypes
                ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "Environment", 0, 5000, None)
                print("✅ Переменные окружения обновлены")
            else:
                print("ℹ️ FFmpeg уже есть в PATH")
            
            winreg.CloseKey(key)
            
        except Exception as e:
            print(f"⚠️ Не удалось добавить в PATH автоматически: {e}")
            print(f"🔧 Добавьте вручную: {install_dir / 'bin'}")
        
        # Проверяем установку
        os.environ["PATH"] = str(install_dir / "bin") + ";" + os.environ.get("PATH", "")
        
        import subprocess
        try:
            result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print("✅ FFmpeg успешно установлен и работает!")
                print(f"📋 Версия: {result.stdout.split()[2]}")
            else:
                print("❌ FFmpeg установлен, но не работает")
        except Exception as e:
            print(f"❌ Ошибка проверки FFmpeg: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка установки FFmpeg: {e}")
        return False

def test_ffmpeg():
    """Проверка работы FFmpeg"""
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ FFmpeg работает!")
            print(f"📋 Версия: {result.stdout.split()[2]}")
            return True
        else:
            print("❌ FFmpeg не работает")
            return False
    except FileNotFoundError:
        print("❌ FFmpeg не найден")
        return False
    except Exception as e:
        print(f"❌ Ошибка проверки FFmpeg: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Проверка FFmpeg...")
    if test_ffmpeg():
        print("🎉 FFmpeg уже установлен и работает!")
    else:
        print("📦 Установка FFmpeg...")
        if install_ffmpeg_windows():
            print("🎉 FFmpeg успешно установлен!")
            print("🔄 Перезапустите PowerShell/Command Prompt чтобы изменения PATH вступили в силу")
        else:
            print("❌ Не удалось установить FFmpeg автоматически")
            print("🔧 Установите вручную:")
            print("1. Скачайте с https://ffmpeg.org/download.html")
            print("2. Распакуйте в C:\\ffmpeg")
            print("3. Добавьте C:\\ffmpeg\\bin в PATH")
