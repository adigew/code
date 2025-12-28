from predictor import HybridPredictor

if __name__ == "__main__":
    # Instantiate the predictor. This will load all the models.
    predictor = HybridPredictor()

    # Example 1: Clearly Phishing (should be caught by XGBoost)
    email_phishing = """
    Konu: Banka Hesabınızda Şüpheli Hareket Tespit Edildi! Lütfen hemen doğrulayın.
    Sayın Müşterimiz, Güvenlik sistemimiz, hesabınızda olağandışı bir giriş denemesi tespit etmiştir. 
    Hesabınızın güvenliğini sağlamak amacıyla geçici olarak askıya alınmıştır. 
    Lütfen http://login-bank-validate-user-account.com/verify adresine tıklayarak kimliğinizi doğrulayın.
    """

    # Example 2: Clearly Legitimate (should be cleared by XGBoost)
    email_legitimate = """
    Konu: Yarınki Toplantı Hakkında
    Merhaba,
    Yarın saat 10:00'da yapacağımız proje toplantısının gündemini ekte bulabilirsiniz.
    Lütfen gözden geçirin.
    İyi çalışmalar.
    """

    # Example 3: Ambiguous (might escalate to Llama-3)
    email_ambiguous = """
    Konu: Tebrikler, Amazon alışverişiniz için bir hediye kazandınız!
    Merhaba, son zamanlardaki sadakatiniz için teşekkür ederiz. Size özel bir hediye çeki tanımlandı.
    Ödülünüzü almak ve hesabınıza eklemek için lütfen Amazon hesabınızla giriş yapın.
    """
    
    emails_to_test = {
        "Açık Oltalama E-postası": email_phishing,
        "Meşru E-posta": email_legitimate,
        "Şüpheli E-posta": email_ambiguous
    }

    for name, email in emails_to_test.items():
        print(f"\n--- Analyzing: {name} ---")
        result = predictor.predict_email(email)
        print(f"  -> Final Prediction: {result['Final Prediction']}")
        print(f"  -> Decision Tier: {result['Decision Tier']}")
        print(f"  -> XGBoost Phishing Probability: {result['XGBoost Phishing Probability']}")
        if result['Final Prediction'] == 'Phishing':
            print(f"  -> XAI Explanation:\n     {result['XAI Explanation'].replace(chr(10), ' ')}")
        print("--------------------------------" + "-" * len(name))
