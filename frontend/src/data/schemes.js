// Scheme information taken only from the PDFs in /schemes.
// No eligibility rules or benefit amounts are invented here.
export const schemes = [
  {
    id: "pm-kisan",
    short: "PM-KISAN",
    full: "Pradhan Mantri Kisan Samman Nidhi",
    icon: "farmer",
    image: "/images/pm-kisan.png",
    tint: "mint",
    tagline: "Income support to farmers across India.",
    ministry: "Ministry of Agriculture & Farmers' Welfare",
    source: "pm_kisan.pdf",
    overview:
      "With a view to provide income support to all landholding farmers' families in the country having cultivable land, the Central Government implemented the Pradhan Mantri Kisan Samman Nidhi (PM-KISAN) as a Central Sector Scheme. (Source: pm_kisan.pdf, p.2)",
    sections: [
      {
        key: "objectives",
        label: "Objectives",
        items: [
          "Supplement the financial needs of landholding farmer families in procuring inputs for crop health and appropriate yields, and for domestic needs. (p.2)",
          "Provide income support through direct benefit transfer to eligible farmer families. (p.2)",
        ],
      },
      {
        key: "eligibility",
        label: "Eligibility",
        items: [
          "A landholder farmer's family: husband, wife and minor children who own cultivable land as per land records of the concerned State/UT. (p.2)",
          "Benefit is subject to the exclusion categories listed in the guidelines, including institutional landholders, certain pensioners, income-tax payers and registered professionals. (p.2–3)",
          "Non-resident Indian landholding families are excluded from benefits. (p.3)",
        ],
      },
      {
        key: "benefits",
        label: "Benefits",
        items: [
          "Rs. 6,000 per year is released by the Central Government directly into the bank accounts of eligible farmers under Direct Benefit Transfer mode. (p.2)",
        ],
      },
      {
        key: "documents",
        label: "Required documents",
        items: [
          "States prepare a database of eligible families capturing name, age, gender, category (SC/ST), Aadhaar number, bank account number and mobile number. (p.6)",
          "Names must be entered in land records; States/UTs identify beneficiaries and upload details to the PM-Kisan portal. (p.4, p.8)",
        ],
      },
      {
        key: "application",
        label: "Application procedure",
        items: [
          "Beneficiaries are identified by the respective State/UT governments and their details uploaded on the PM-Kisan portal (pmkisan.gov.in). (p.8–9)",
          "Eligible lists are published at village level; families wrongly excluded get an opportunity to represent their case. (p.7)",
        ],
      },
    ],
    faqs: [
      {
        q: "How much financial benefit is provided?",
        a: "Rs. 6,000 per year is transferred directly into eligible farmers' bank accounts under DBT. (pm_kisan.pdf, p.2)",
      },
      {
        q: "Who is considered a farmer's family?",
        a: "A family comprising husband, wife and minor children owning cultivable land as per land records. (p.2)",
      },
      {
        q: "Where are beneficiary details maintained?",
        a: "On the PM-Kisan portal, with States/UTs uploading farmer details. (p.8–9)",
      },
    ],
  },
  {
    id: "pm-jay",
    short: "PM-JAY",
    full: "Ayushman Bharat Pradhan Mantri Jan Arogya Yojana",
    icon: "health",
    image: "/images/pm-jay.png",
    tint: "sky",
    tagline: "Health coverage for eligible families.",
    ministry: "National Health Authority",
    source: "pm_jay.pdf",
    overview:
      "The National Health Authority's user guidelines describe the national health benefit package available under AB PM-JAY: cashless and paperless hospitalisation cover for eligible poor and vulnerable families at empanelled hospitals. (Source: pm_jay.pdf, p.5–9)",
    sections: [
      {
        key: "objectives",
        label: "Objectives",
        items: [
          "Reduce catastrophic health expenditure and out-of-pocket healthcare spending. (p.5)",
          "Improve access to quality healthcare and reduce unmet needs of poor and vulnerable families. (p.5)",
        ],
      },
      {
        key: "eligibility",
        label: "Eligibility",
        items: [
          "Families under SECC deprivation criteria D1, D2, D3, D4, D5 and D7. (p.5)",
          "Automatically Included categories and about 11 defined categories of urban unorganised workers in the SECC database. (p.5)",
          "Estimated existing RSBY beneficiary families not figuring in SECC are also covered. (p.5)",
        ],
      },
      {
        key: "benefits",
        label: "Benefits",
        items: [
          "Health benefits are provided on a cashless and paperless basis at any Empanelled Health Care Provider (EHCP), subject to the available sum insured. (p.9)",
          "Health Benefit Packages cover hospitalisation, day care treatment, follow-up care, and pre- and post-hospitalisation expenses. (p.5)",
          "Payment in special cases during hospital admission is addressed in section 1.4 of the guidelines. (p.9)",
        ],
      },
      {
        key: "documents",
        label: "Required documents",
        items: [
          "Eligibility is based on the State/UT Socio-Economic Caste Census (SECC) database and categories defined in the guidelines. (p.5)",
          "Beneficiaries are identified through SECC deprivation criteria / automatic inclusion / urban unorganised worker categories. (p.5)",
        ],
      },
      {
        key: "application",
        label: "Application procedure",
        items: [
          "Eligible families are identified from the SECC database of the State/UT. (p.5)",
          "Treatment is availed at empanelled hospitals; hospitals process pre-authorisation and claims through the prescribed package rates. (p.3, p.9)",
        ],
      },
    ],
    faqs: [
      {
        q: "Is treatment cashless?",
        a: "Yes — benefits under AB PM-JAY are available on a cashless and paperless basis at empanelled hospitals, subject to the available cover. (pm_jay.pdf, p.9)",
      },
      {
        q: "Which families are eligible?",
        a: "Families identified through SECC deprivation criteria D1–D5 and D7, automatically included categories, urban unorganised workers, and existing RSBY families. (p.5)",
      },
      {
        q: "What expenses are covered?",
        a: "Hospitalisation, day care, follow-up care and pre/post hospitalisation expenses as per the Health Benefit Packages. (p.5)",
      },
    ],
  },
  {
    id: "pm-ujjwala",
    short: "PM Ujjwala Yojana",
    full: "Pradhan Mantri Ujjwala Yojana (Ujjwala 2.0)",
    icon: "cylinder",
    image: "/images/pm-ujjwala.png",
    tint: "peach",
    tagline: "Clean cooking fuel for rural and urban households.",
    ministry: "Ministry of Petroleum & Natural Gas",
    source: "PM_Ujjwala_Yojana_Complete_Guide.pdf",
    overview:
      "A flagship welfare scheme implemented by the Ministry of Petroleum and Natural Gas through public-sector Oil Marketing Companies, providing deposit-free LPG connections and a targeted refill subsidy. (Source: PM_Ujjwala_Yojana_Complete_Guide.pdf, p.1)",
    sections: [
      {
        key: "objectives",
        label: "Objectives",
        items: [
          "Provide deposit-free LPG connections to eligible women from disadvantaged households. (p.1)",
          "Improve access to clean cooking fuel through OMCs: IOCL, BPCL and HPCL. (p.1)",
        ],
      },
      {
        key: "eligibility",
        label: "Eligibility",
        items: [
          "Applicant must be an adult woman of at least 18 years of age. (p.2)",
          "There must be no other LPG connection from any OMC in the same household. (p.2)",
          "Applicant must belong to an eligible socio-economic category such as SC/ST households or PMAY/AAY beneficiaries. (p.2)",
        ],
      },
      {
        key: "benefits",
        label: "Benefits",
        items: [
          "Government cash assistance of Rs. 2,050 for a 14.2 kg cylinder connection and Rs. 1,300 for a 5 kg connection. (p.2)",
          "First LPG refill and gas stove provided free of cost by OMCs under Ujjwala 2.0. (p.2)",
          "Targeted subsidy of Rs. 300 per 14.2 kg cylinder, up to 9 refills per year via DBT (pro-rated for 5 kg cylinders). (p.1–2)",
        ],
      },
      {
        key: "documents",
        label: "Required documents",
        items: [
          "Duly filled and signed PMUY KYC application form. (p.3)",
          "Aadhaar card, or valid proof of address such as Voter ID, Driving Licence, Ration Card, electricity/water bill. (p.3)",
          "Ration card showing household members with Aadhaar numbers of adult members; bank passbook/account number and IFSC. (p.3)",
          "Category/deprivation proof and a recent passport-size photograph. (p.3)",
        ],
      },
      {
        key: "application",
        label: "Application procedure",
        items: [
          "Visit www.pmuy.gov.in and click 'Apply for New Ujjwala 2.0 Connection'. (p.3)",
          "Choose an OMC (Indane, Bharatgas or HP Gas), select state, district and a preferred local distributor. (p.3)",
          "Authenticate via mobile OTP and Aadhaar e-KYC, fill family and bank details, upload documents and submit. (p.3)",
        ],
      },
    ],
    faqs: [
      {
        q: "Who can apply?",
        a: "An adult woman (18+), with no existing household LPG connection, from an eligible socio-economic category. (p.2)",
      },
      {
        q: "What assistance is provided?",
        a: "Rs. 2,050 (14.2 kg) or Rs. 1,300 (5 kg) connection assistance, free first refill and stove under Ujjwala 2.0. (p.2)",
      },
      {
        q: "How is the refill subsidy given?",
        a: "Rs. 300 per cylinder for up to 9 refills a year is credited to the Aadhaar-linked bank account via DBT. (p.2)",
      },
    ],
  },
  {
    id: "pmay-g",
    short: "PMAY-G",
    full: "Pradhan Mantri Awaas Yojana – Gramin",
    icon: "house",
    image: "/images/pmay-g.png",
    tint: "lavender",
    tagline: "Housing assistance for eligible rural families.",
    ministry: "Ministry of Rural Development",
    source: "pmay_g.pdf",
    overview:
      "PMAY-G aims to provide pucca houses with basic amenities to all eligible houseless households and households living in kutcha and dilapidated houses in rural areas. (Source: pmay_g.pdf, p.16)",
    sections: [
      {
        key: "objectives",
        label: "Objectives",
        items: [
          "Provide pucca houses with basic amenities to eligible houseless households and those in kutcha/dilapidated houses in rural areas. (p.16)",
          "Achieve the objective of 'Housing for All' through identified eligible households. (p.16)",
        ],
      },
      {
        key: "eligibility",
        label: "Eligibility",
        items: [
          "Eligible houseless households and households living in kutcha and dilapidated houses in rural areas. (p.16)",
          "Potential households are captured through the Awaas+ survey, verified and validated before inclusion in the Permanent Wait List. (p.7)",
          "Priority lists are verified by the Gram Sabha / village-level body. (Contents, p.13–14)",
        ],
      },
      {
        key: "benefits",
        label: "Benefits",
        items: [
          "Unit assistance of Rs. 1.20 lakh in plains and Rs. 1.30 lakh in hill states/UTs, North-Eastern states, difficult areas and identified LWE districts. (p.6)",
          "House size increased to 25 sq. m. with a hygienic cooking space. (p.6)",
          "Beneficiaries are entitled to 90/95 person-days of unskilled labour under MGNREGS. (p.6)",
          "Assistance to avail institutional finance up to Rs. 70,000. (p.9)",
        ],
      },
      {
        key: "documents",
        label: "Required documents",
        items: [
          "Household details captured in the Awaas+ survey, including a geo-tagged photograph of the present dwelling and proposed site. (p.7)",
          "Inclusion in the verified priority list and Permanent Wait List maintained by the State/UT. (p.7)",
        ],
      },
      {
        key: "application",
        label: "Application procedure",
        items: [
          "Details of potentially eligible households are captured through the Awaas+ mobile application. (p.7)",
          "Priority lists are prepared, verified by the Gram Sabha, and finalised into the Permanent Wait List. (Contents, p.13–16)",
          "States/UTs assist beneficiaries in house construction using approved design typologies. (p.8)",
        ],
      },
    ],
    faqs: [
      {
        q: "What is the unit assistance?",
        a: "Rs. 1.20 lakh in plains and Rs. 1.30 lakh in hill states/UTs, North-Eastern states, difficult areas and specified LWE districts. (p.6)",
      },
      {
        q: "How are beneficiaries identified?",
        a: "Through the Awaas+ survey, verified priority lists and Gram Sabha verification before inclusion in the Permanent Wait List. (p.7)",
      },
      {
        q: "Is MGNREGS labour linked to this scheme?",
        a: "Yes — beneficiaries are entitled to 90/95 person-days of unskilled labour from MGNREGS. (p.6)",
      },
    ],
  },
];

export const schemeById = Object.fromEntries(schemes.map((s) => [s.id, s]));
