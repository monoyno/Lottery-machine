import random
import getpass
import base64 
import sys   
import os    

# --- 設定値 ---
MIN_NUMBER = 1
MAX_NUMBER = 100 # 初期の上限値
# デフォルト範囲の定数を定義
DEFAULT_MIN = 1
DEFAULT_MAX = 100

# --- 認証情報の設定(パスワードを忘れたときはここを見てね) ---
USERS = {
    "admin": "admin", # 管理ユーザー
}
current_user = None

_H_ = 'VGhhbmsgeW91IGZvciB1c2luZyB0aGlzIHRvb2whDQpDcmVhdGVkIGJ5IGFsb25lX2RscA=='

# --- くじ引きのデータ初期化関数 ---
def initialize_lottery_data():
    """ プログラム起動時の初期化、およびリセット時に使用する """
    global available_numbers, drawn_results, used_names, drawn_numbers_set
    # 設定された範囲 (MIN_NUMBER～MAX_NUMBER) で数字のリストを作成
    available_numbers = list(range(MIN_NUMBER, MAX_NUMBER + 1))
    drawn_results = {} 
    used_names = set() 
    drawn_numbers_set = set()

initialize_lottery_data() # プログラム起動時に初期化

is_lottery_active = True 

# --- ログインとログアウトの関数 ---
def login():
    """ ユーザー名とパスワードを入力させ、認証する関数 """
    global current_user
    
    print("\nログイン")
    username = input("   ユーザー名: ").strip()
    # getpass.getpass() を使用して、パスワード入力時に文字を非表示にする
    password = getpass.getpass("   パスワード: ").strip()
    
    if username in USERS and USERS[username] == password:
        current_user = username
        print(f"管理者としてログインします。")
        if current_user == list(USERS.keys())[0]: 
             print("helpでコマンド一覧を表示できます。")
        return True
    else:
        print("ユーザー名またはパスワードが間違っています。")
        return False

def logout():
    """ 現在のユーザーセッションを終了する関数 """
    global current_user
    if current_user:
        print(f"\nログアウトしました。")
        current_user = None
    else:
        print("\n現在、誰もログインしていません。")

# --- くじ引き関数 ---
def draw_lottery(name):
    """ 名前をチェックした後、抽選を実行する関数 """
    global available_numbers, drawn_results, used_names, drawn_numbers_set, MIN_NUMBER, MAX_NUMBER

    if name in used_names:
        print(f"{name} さんは既にくじを引いています。くじはお一人様一回限りです。")
        return False

    if not available_numbers:
        print(f"抽選できる数字がありません。部員にお問い合わせください。")
        return False

    winning_number = random.choice(available_numbers)
    available_numbers.remove(winning_number)
    
    drawn_results[name] = winning_number
    drawn_numbers_set.add(winning_number)
    used_names.add(name) 

    print(f"\n{name} さんの当選数字は... **{winning_number}** です！")
    print(f"(残りのくじの数: {len(available_numbers)})")
    return True

# --- リセット関数 ---
def reset_lottery():
    """ くじと使用された名前をリセットする関数 """
    global is_lottery_active
    
    initialize_lottery_data() # 設定された範囲でデータを初期化
    is_lottery_active = True
    
    print(f"\n抽選結果、名前の利用履歴をリセットしました。(範囲: {MIN_NUMBER}～{MAX_NUMBER})")

# --- 管理者コマンド処理関数 ---
def handle_admin_command(command_line):
    """
    管理者モードで入力されたコマンド処理
    """
    global available_numbers, drawn_results, used_names, drawn_numbers_set, is_lottery_active
    global MIN_NUMBER, MAX_NUMBER, DEFAULT_MIN, DEFAULT_MAX
    global USERS, current_user 
    
    parts = command_line.split()
    if not parts:
        return

    command = parts[0].lower()
    
    # --- passwd 認証情報変更コマンド(reset -reするか普通に消しちゃうとデフォルトにリセットされるから注意ね！) ---
    if command == 'passwd':
        
        # フラグ設定
        change_user = '-user' in parts
        change_pass = '*' in parts or len(parts) == 1 # *がない場合も、引数がpasswdのみならパスワード変更
        
        # どの変更を行うかをチェック
        if not change_user and not change_pass and len(parts) > 1:
            print("無効なオプションです。ユーザー名変更は『passwd -user』、パスワード変更は『passwd』または『passwd *』を使用してください。")
            return
            
        old_username = list(USERS.keys())[0] # 現在の管理者ユーザー名を取得
        
        new_username = old_username
        new_password = USERS[old_username]
        
        print("\n--- 管理者認証情報変更 ---")

        # 1. ユーザー名変更
        if change_user:
            temp_new_username = input("   新しいユーザー名: ").strip()
            if not temp_new_username:
                print("ユーザー名が空欄です。変更をキャンセルします。")
                return
            new_username = temp_new_username
            
        # 2. パスワード変更
        if change_pass:
            # getpass.getpass() でパスワードを非表示
            temp_new_password = getpass.getpass("   新しいパスワード: ").strip() 
            if not temp_new_password:
                print("パスワードが空欄です。変更をキャンセルします。")
                return
            new_password = temp_new_password

        # 変更の適用
        if change_user or change_pass:
            # 古いエントリを削除し、新しい認証情報を設定
            USERS.pop(old_username)
            USERS[new_username] = new_password
            
            # ログイン中のユーザー名が変更された場合は、current_userも更新
            if current_user == old_username:
                current_user = new_username
            
            print(f"\n認証情報を更新しました。")
            if change_user:
                 print(f"   新しいユーザー名: '{new_username}'")
            if change_pass:
                 print(f"   新しいパスワード:(非表示)")
            print(f"   (ログイン中のユーザー名: '{current_user}' に更新されました)")
        else:
             print("変更オプションが指定されませんでした。")
        return
    
    # --- list name ---
    elif command == 'list' and len(parts) > 1 and parts[1].lower() == 'name':
        print("\n--- 使用済み名前リスト ---")
        if used_names:
            print(f"合計 {len(used_names)} 件:")
            # 名前をソートして表示
            for name in sorted(list(used_names)):
                # 抽選済みの名前には数字を表示
                status = f" (数字: {drawn_results[name]})" if name in drawn_results else " (数字未割り当て)"
                print(f"- {name}{status}")
        else:
            print("使用済みの名前はありません。")
        print("---------------------------\n")
        return
        
    # --- list number ---
    elif command == 'list' and len(parts) > 1 and parts[1].lower() == 'number':
        if len(parts) < 3:
            print("コマンド形式が正しくありません。オプションを追加してください。: list number [available/drawn]")
            return
        
        sub_command = parts[2].lower()
        if sub_command == 'available':
            print(f"\n--- 抽選可能なくじの数字 ({MIN_NUMBER}-{MAX_NUMBER}) ---")
            print(f"合計 {len(available_numbers)} 個:")
            # 数字を一行にまとめて表示
            print(f"{available_numbers}")
            print("-------------------------------------------------\n")
        elif sub_command == 'drawn':
            print(f"\n--- 抽選済みの数字 ({MIN_NUMBER}-{MAX_NUMBER}) ---")
            print(f"合計 {len(drawn_numbers_set)} 個:")
            # 数字を一行にまとめて表示
            print(f"{sorted(list(drawn_numbers_set))}")
            print("-------------------------------------------\n")
        else:
            print("無効なオプションです。『available』または『drawn』を指定してください。")
        return

    # --- clear history(正味これ使わんから消しても良き) ---
    elif command == 'clear' and len(parts) > 1 and parts[1].lower() == 'history':
        # 履歴をクリアし、くじの山を現在の範囲で再構築
        drawn_results.clear()
        used_names.clear()
        drawn_numbers_set.clear()
        
        # available_numbersを現在の範囲全体で再構築
        available_numbers = list(range(MIN_NUMBER, MAX_NUMBER + 1))
        
        print("\n抽選結果と名前の利用履歴をすべて削除しました。")
        print(f"   くじは ({MIN_NUMBER}-{MAX_NUMBER}) の状態に戻りました。")
        return

    # --- set number 範囲設定コマンド(でかすぎる数字は何故か無効になるよ) ---
    elif command == 'set' and len(parts) > 1 and parts[1].lower() == 'number':
        
        is_restore = '-restore' in parts
        new_min = MIN_NUMBER
        new_max = MAX_NUMBER
        
        if is_restore:
            if len(parts) > 3:
                 print("『set number -restore』は他の引数と同時に指定できません。")
                 return
            
            new_min = DEFAULT_MIN
            new_max = DEFAULT_MAX
            
            if MIN_NUMBER == DEFAULT_MIN and MAX_NUMBER == DEFAULT_MAX:
                print("現在の抽選範囲は既にデフォルト (1-100) です。")
                return

        elif len(parts) == 3:
            range_str = parts[2]
            try:
                min_str, max_str = range_str.split('-')
                new_min = int(min_str)
                new_max = int(max_str)
            except ValueError:
                print("範囲の指定形式が不正です。例: 1-20")
                return

            if new_min < 1 or new_max > 9999 or new_min >= new_max:
                print("無効な範囲です。最小値は1以上、最大値は最小値より大きく指定してください。")
                return
        
        else:
            print("コマンド形式が正しくありません: set number [最小値-最大値] または set number -restore")
            return

        # 範囲を更新し、available_numbersを再構築 (履歴は保持)
        MIN_NUMBER = new_min
        MAX_NUMBER = new_max
        new_all_numbers = set(range(MIN_NUMBER, MAX_NUMBER + 1))
        available_numbers = list(new_all_numbers - drawn_numbers_set)
        available_numbers.sort()
        
        print(f"抽選範囲を **{MIN_NUMBER}** から **{MAX_NUMBER}** に設定しました。")
        print(f"(注意: 抽選済みの名前と数字の履歴は保持されています。残りのくじの数: {len(available_numbers)})")
        return

    # --- stop/start コマンドの処理 ---
    elif command == 'stop':
        if is_lottery_active:
            is_lottery_active = False
            print("くじ引きを一時停止しました。")
        else:
            print("くじ引きは一時停止中です。部員にお問い合わせください。")
            
    elif command == 'start':
        if not is_lottery_active:
            is_lottery_active = True
            print("くじ引きを再開しました。一般ユーザーは抽選可能です。")
        else:
            print("くじ引きは既に実行中です。")

    # --- 既存のコマンド処理 ---
    elif command == 'logout':
        logout()
        
    elif command == 'reset':
        
        option_provided = len(parts) > 1
        
        if option_provided:
            # -re オプションが指定された場合
            if parts[1].lower() == '-re':
                # プログラムの再起動
                print("\nくじ引き装置を再起動します。")
                print("再起動中...")
                # 現在のプロセスを置き換え、スクリプトを再実行
                os.execv(sys.executable, [sys.executable] + sys.argv) 
                
            else:
                # -re 以外のオプションが指定された場合
                print(f"無効なオプション: {parts[1]}。再起動する場合は『reset -re』を使用してください。")
                return
        
        # オプションが指定されなかった場合通常リセット
        else:
            reset_lottery()
        
    elif command == 'status':
        print("\n--- 管理者ステータス ---")
        admin_user_display = list(USERS.keys())[0] if USERS else "未設定"
        print(f"ログインユーザー: {current_user}")
        print(f"設定されている管理者ユーザー: {admin_user_display}")
        print(f"**抽選範囲**: {MIN_NUMBER} から {MAX_NUMBER}")
        print(f"**くじ引き状態**: {'実行中 (Active)' if is_lottery_active else '一時停止中 (Stopped)'}")
        print(f"残りのくじの数: {len(available_numbers)}")
        print(f"既に使用された名前の数: {len(used_names)}")
        print(f"抽選結果 ({len(drawn_results)}件): {drawn_results}")
        print("-------------------------\n")

    elif command == 'delete':
        if len(parts) < 3 or parts[1].lower() != 'name':
            print("コマンド形式が正しくありません: delete name [名前] [-n 数字]")
            return
        
        target_name = parts[2]
        assigned_number = None

        if '-n' in parts:
            try:
                n_index = parts.index('-n')
                if n_index + 1 < len(parts):
                    assigned_number = int(parts[n_index + 1])
                else:
                    print("-n オプションには数字が必要です。")
                    return
            except ValueError:
                print("-n オプションの後に有効な数字を指定してください。")
                return

        # 1. 名前を使用済みにする処理
        if target_name in used_names:
            print(f"'{target_name}' は既に使用済みリストにあります。")
        else:
            used_names.add(target_name)
            print(f"'{target_name}' を使用済みリストに追加しました。")

        # 2. 数字を使用済みにする処理
        if assigned_number is not None:
            if MIN_NUMBER <= assigned_number <= MAX_NUMBER: 
                if assigned_number in available_numbers:
                    available_numbers.remove(assigned_number)
                    drawn_numbers_set.add(assigned_number)
                    print(f"{assigned_number} を抽選済みにしました。")
                    print(f"(残りのくじの数: {len(available_numbers)})")
                else:
                    print(f"{assigned_number} は既に使用済みです。")
            else:
                print(f"指定された数字は現在の抽選範囲 ({MIN_NUMBER} から {MAX_NUMBER}) の範囲外です。")
        
    elif command == 'restore':
        if len(parts) != 3 or parts[1].lower() != 'name':
            print("コマンド形式が正しくありません: restore name [名前]")
            return
        
        target_name = parts[2]
        
        if target_name in used_names:
            used_names.remove(target_name)
            print(f"'{target_name}' を使用済みリストから削除しました。再度抽選が可能です。")
        else:
            print(f"'{target_name}' は使用済みリストにありませんでした。")

        if target_name in drawn_results:
            restored_number = drawn_results.pop(target_name)
            
            if MIN_NUMBER <= restored_number <= MAX_NUMBER:
                drawn_numbers_set.remove(restored_number)
                
                if restored_number not in available_numbers:
                    available_numbers.append(restored_number)
                    available_numbers.sort()
                    print(f"割り当てられていた数字 {restored_number} をくじの山に戻しました。")
                    print(f"(残りのくじの数: {len(available_numbers)})")
                else:
                    print(f"{restored_number} は既にくじの山に戻っていました。")
            else:
                drawn_numbers_set.remove(restored_number)
                print(f"{restored_number} は現在の抽選範囲外のため、くじの山には戻しませんでした。")
        else:
            print(f"'{target_name}' は抽選結果の履歴にありませんでした。数字は変更されていません。")
        
    elif command == 'help':
        print("\n--- 管理者コマンドヘルプ ---")
        print("stop         : くじ引きを一時停止します。")
        print("start        : くじ引きを再開します。")
        print("list name    : 使用済み名前の全一覧を表示します。")
        print("list number [available/drawn]: 抽選可能/抽選済みの数字の一覧を表示します。")
        print("clear history: 抽選結果と名前の履歴のみを削除し、くじの山を元に戻します。")
        print("set number [最小値-最大値] : 抽選範囲を変更します。例: set number 1-50")
        print("set number -restore      : 抽選範囲をデフォルト (1-100) に戻します。")
        print("passwd       : 管理者パスワードを変更します。-userでユーザー名を変更します。")
        print("passwdで変更したパスワード、ユーザー名はくじ引き装置を再起動するとリセットされます。")
        print("logout       : ログアウトして、一般抽選モードに戻ります。")
        print("reset        : **くじと名前の履歴をすべてリセット**します。")
        print("reset -re    : **プログラムを完全に再起動**します。実行中のコード変更を反映させる際に使用します。")
        print("status       : 現在のくじと名前の利用状況を表示します。")
        print("delete name [名前] [-n 数字]: 指定した名前を使用済みにします。-nで数字も抽選済みに。")
        print("restore name [名前]: 名前を使用可能に戻し、割り当てられた数字をくじの山に戻します。")
        print("help         : このヘルプを表示します。")
        print("-----------------------------\n")

    else:
        print(f"不明なコマンド: {command} (helpで一覧を確認してください)")


# --- メイン実行ループ ---

print(f"--- くじ引き装置起動！！！ ---")
print("くじ引きはお一人様一回までです。お名前を入力してEnterを押してください。")
print("-------------------------------------------------------")

while True:
    if current_user in USERS: 
        # 管理者モード
        prompt = f"{current_user} ({MIN_NUMBER}-{MAX_NUMBER}) > "
        user_input = input(prompt).strip()
        
        if user_input.lower() == 'q':
            print("\nくじ引きをを終了します。")
            break
        
        if user_input.lower() == 'egg':
            try:
                decoded_message = base64.b64decode(_H_).decode('utf-8')
                print(f"\n{decoded_message}")
            except Exception:
                pass 
            continue 

        handle_admin_command(user_input)
        
    else:
        # 一般抽選モード (未ログイン)
        prompt = "お名前を入力してEnter: "
        user_input = input(prompt).strip()

        if user_input.lower() == 'q':
            print("\nくじ引きを終了します。")
            break
        
        elif user_input.lower() == 'login':
            if not current_user:
                login()
            
        elif user_input.strip() != '':
            # 一時停止状態のチェック
            if not is_lottery_active:
                print("現在、くじ引きは一時停止中です。部員にお問い合わせください。")
            else:
                # 名前が入力された場合 (ログイン状態に関わらず抽選)
                draw_lottery(user_input)
            
        else:
            print("無効な入力です。")
