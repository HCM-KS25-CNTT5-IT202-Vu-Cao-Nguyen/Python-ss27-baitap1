from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, initial_balance=0):
        self.__balance = initial_balance
        self._account_number = account_number
        self._owner_name = owner_name

    @property
    def balance(self):
        return self.__balance


    def _set_balance(self, value):
        self.__balance = value

    @property
    def owner_name(self):
        return self._owner_name

    @owner_name.setter
    def owner_name(self, value):
        self._owner_name = " ".join(value.strip().split()).upper()

    @property
    def account_number(self):
        return self._account_number

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    def __str__(self):
        return (f"[{self.__class__.__name__}] {self.owner_name} "
                f"| STK: {self.account_number} "
                f"| Số dư: {self.balance:,.0f} VND")


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, interest_rate, initial_balance=0):
        super().__init__(account_number, owner_name, initial_balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        self._set_balance(self.balance + amount)
        print(f"Nạp tiền thành công! Số dư mới: {self.balance:,.0f} VND")

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")
        penalty = amount * 0.02
        total = amount + penalty
        if total > self.balance:
            raise ValueError("Số dư không đủ để thực hiện giao dịch.")
        self._set_balance(self.balance - total)
        print(f"Rút tiền thành công!")
        print(f"  Số tiền rút       : {amount:,.0f} VND")
        print(f"  Phí phạt rút sớm  : {penalty:,.0f} VND")
        print(f"  Số dư còn lại     : {self.balance:,.0f} VND")

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)
        print(f"  Lãi suất năm      : {self.interest_rate * 100:.1f}%")
        print(f"  Tiền lãi nhận được: +{interest:,.0f} VND")
        print(f"  Số dư sau lãi     : {self.balance:,.0f} VND")


class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, credit_limit, initial_balance=0):
        super().__init__(account_number, owner_name, initial_balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        self._set_balance(self.balance + amount)
        print(f"Nạp tiền (trả nợ) thành công! Số dư mới: {self.balance:,.0f} VND")

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép.")
        self._set_balance(self.balance - amount)
        print(f"Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
        print(f"  Số tiền rút   : {amount:,.0f} VND")
        print(f"  Số dư hiện tại: {self.balance:,.0f} VND")


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5_000_000:
            cashback = amount * 0.01
            self._set_balance(self.balance + cashback)
            print(f"  [Ưu đãi Premium]: Hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")
            return cashback
        return 0

class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number, owner_name, interest_rate, initial_balance=0):
        super().__init__(account_number, owner_name, interest_rate, initial_balance)

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        self._set_balance(self.balance + amount)
        print(f"Nạp tiền thành công!")
        # Trigger cashback if eligible
        self.cashback_reward(amount)
        print(f"  Số dư mới     : {self.balance:,.0f} VND")


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"  [VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print(f"  Thanh toán qua VNPay thành công!")


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"  [Viettel Money]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print(f"  Thanh toán qua Viettel Money thành công!")


def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")

def print_separator(title=""):
    if title:
        print(f"\n--- {title} ---")
    else:
        print("-" * 46)


def select_account_from_list(accounts, current_account):
    others = [a for a in accounts if a.account_number != current_account.account_number]
    if not others:
        print("Không có tài khoản khác trong hệ thống.")
        return None
    print("Danh sách tài khoản khác:")
    for i, acc in enumerate(others, 1):
        print(f"  {i}. {acc}")
    try:
        choice = int(input("Chọn tài khoản (số thứ tự): "))
        if 1 <= choice <= len(others):
            return others[choice - 1]
        print("Lựa chọn không hợp lệ.")
        return None
    except ValueError:
        print("Nhập sai định dạng.")
        return None


def feature_1_open_account(accounts):
    print_separator("CHỌN LOẠI TÀI KHOẢN")
    print("1. Savings Account (Tài khoản Tiết kiệm)")
    print("2. Credit Account  (Tài khoản Tín dụng)")
    print("3. Hybrid Account  (Tài khoản Đa năng)")
    try:
        acc_type = int(input("Chọn loại tài khoản (1-3): "))
    except ValueError:
        print("Lựa chọn không hợp lệ.")
        return None

    account_number = input("Nhập số tài khoản 10 chữ số: ").strip()
    if not BaseAccount.validate_account_number(account_number):
        print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        return None

    raw_name = input("Nhập tên chủ tài khoản: ")
    normalized = " ".join(raw_name.strip().split()).upper()

    try:
        if acc_type == 1:
            rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
            acc = SavingsAccount(account_number, normalized, rate)
            print(f"\nMở tài khoản Tiết kiệm thành công!\nChủ tài khoản: {acc.owner_name}")
        elif acc_type == 2:
            limit = float(input("Nhập hạn mức tín dụng (VND, ví dụ 20000000): "))
            acc = CreditAccount(account_number, normalized, limit)
            print(f"\nMở tài khoản Tín dụng thành công!\nChủ tài khoản: {acc.owner_name}")
        elif acc_type == 3:
            rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
            acc = HybridAccount(account_number, normalized, rate)
            print(f"\nMở tài khoản Hybrid thành công!\nChủ tài khoản: {acc.owner_name}")
        else:
            print("Loại tài khoản không hợp lệ.")
            return None

        accounts.append(acc)
        return acc
    except ValueError as e:
        print(f"Lỗi: {e}")
        return None


def feature_2_account_info(current_account):
    if not current_account:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return
    print_separator("THÔNG TIN TÀI KHOẢN HIỆN TẠI")
    print(f"  Loại tài khoản : {current_account.__class__.__name__}")
    print(f"  Ngân hàng      : {current_account.bank_name}")
    print(f"  Số tài khoản   : {current_account.account_number}")
    print(f"  Chủ tài khoản  : {current_account.owner_name}")
    print(f"  Số dư          : {current_account.balance:,.0f} VND")
    if hasattr(current_account, 'interest_rate'):
        print(f"  Lãi suất       : {current_account.interest_rate * 100:.1f}% / năm")
    if hasattr(current_account, 'credit_limit'):
        print(f"  Hạn mức TD     : {current_account.credit_limit:,.0f} VND")
    print(f"\n  MRO: {' -> '.join(c.__name__ for c in type(current_account).__mro__)}")


def feature_3_transaction(current_account):
    if not current_account:
        print("Chưa có tài khoản. Vui lòng mở tài khoản trước.")
        return
    print_separator("GIAO DỊCH NẠP / RÚT TIỀN")
    print("1. Nạp tiền")
    print("2. Rút tiền")
    try:
        choice = int(input("Chọn giao dịch (1-2): "))
        amount = float(input("Nhập số tiền: ").replace(",", ""))
        if choice == 1:
            current_account.deposit(amount)
        elif choice == 2:
            current_account.withdraw(amount)
        else:
            print("Lựa chọn không hợp lệ.")
    except ValueError as e:
        print(f"Lỗi: {e}")


def feature_4_interest(current_account):
    if not current_account:
        print("Chưa có tài khoản.")
        return
    if not hasattr(current_account, 'apply_interest'):
        print("Tài khoản này không hỗ trợ tính lãi định kỳ.")
        return
    print_separator("TÍNH LÃI ĐỊNH KỲ")
    print(f"  Số dư hiện tại : {current_account.balance:,.0f} VND")
    current_account.apply_interest()


def feature_5_overloading(accounts, current_account):
    if not current_account:
        print("Chưa có tài khoản.")
        return
    print_separator("ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING)")
    print(f"  Tài khoản A: {current_account.owner_name} (Số dư: {current_account.balance:,.0f} VND)")
    other = select_account_from_list(accounts, current_account)
    if not other:
        return
    print(f"  Tài khoản B: {other.owner_name} (Số dư: {other.balance:,.0f} VND)")
    try:
        is_less = current_account < other
        total = current_account + other
        result = "NHỎ HƠN" if is_less else "LỚN HƠN HOẶC BẰNG"
        print(f"\n  [__lt__]: Số dư tài khoản A {result} số dư tài khoản B.")
        print(f"  [__add__]: Tổng số tiền cả 2 tài khoản: {total:,.0f} VND")
    except TypeError as e:
        print(f"Lỗi kiểu dữ liệu: {e}")


def feature_6_payment(current_account):
    if not current_account:
        print("Chưa có tài khoản.")
        return
    print_separator("THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN")
    print("1. Thanh toán qua VNPay")
    print("2. Thanh toán qua Viettel Money")
    try:
        choice = int(input("Chọn cổng thanh toán (1-2): "))
        amount = float(input("Nhập số tiền hóa đơn: ").replace(",", ""))
        gateway = VNPayGateway() if choice == 1 else ViettelMoneyGateway() if choice == 2 else None
        if not gateway:
            print("Lựa chọn không hợp lệ.")
            return
        process_payment(gateway, current_account, amount)
    except ValueError as e:
        print(f"Lỗi: {e}")


def select_current_account(accounts):
    if not accounts:
        print("Chưa có tài khoản nào.")
        return None
    print_separator("CHỌN TÀI KHOẢN ĐANG HOẠT ĐỘNG")
    for i, acc in enumerate(accounts, 1):
        print(f"  {i}. {acc}")
    try:
        choice = int(input("Chọn tài khoản (số thứ tự): "))
        if 1 <= choice <= len(accounts):
            return accounts[choice - 1]
    except ValueError:
        pass
    print("Lựa chọn không hợp lệ.")
    return None


def main():
    accounts = []
    current_account = None

    while True:
        print("\n" + "=" * 46)
        print("  VIETCOMBANK DIGIBANK PRO SIMULATOR")
        print("=" * 46)
        if current_account:
            print(f"  Tài khoản hiện tại: {current_account.owner_name}")
        print("1. Mở tài khoản mới")
        print("2. Xem thông tin & MRO")
        print("3. Giao dịch Nạp / Rút tiền")
        print("4. Tính lãi định kỳ")
        print("5. Gộp & So sánh tài khoản (Overloading)")
        print("6. Thanh toán hóa đơn (Duck Typing)")
        print("7. Chọn tài khoản đang hoạt động")
        print("0. Thoát")
        print("=" * 46)

        try:
            choice = int(input("Chọn chức năng: "))
        except ValueError:
            print("Vui lòng nhập số.")
            continue

        if choice == 1:
            new_acc = feature_1_open_account(accounts)
            if new_acc:
                current_account = new_acc
        elif choice == 2:
            feature_2_account_info(current_account)
        elif choice == 3:
            feature_3_transaction(current_account)
        elif choice == 4:
            feature_4_interest(current_account)
        elif choice == 5:
            feature_5_overloading(accounts, current_account)
        elif choice == 6:
            feature_6_payment(current_account)
        elif choice == 7:
            current_account = select_current_account(accounts)
        elif choice == 0:
            print("\nCảm ơn đã trải nghiệm Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Chức năng không hợp lệ.")


if __name__ == "__main__":
    main()