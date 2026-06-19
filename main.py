from graph.workflow import analyze_company

if __name__ == "__main__":
    company = input("Enter company name to analyze: ")
    report = analyze_company(company)
    
    print("\n" + "="*50)
    print("FINAL COMPETITIVE INTELLIGENCE REPORT")
    print("="*50)
    print(report)