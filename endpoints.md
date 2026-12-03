# DragonFi API endpoints

Unofficial reference for the `dragonfi.ph` web API, for use by [`dra-go-nfi`](README.md).

## How this was gathered

Everything below was extracted by **static analysis of the site's own public JavaScript
bundle** (`https://dragonfi.ph/main.167abae13588c7dd.js`, ~11 MB Angular build). Paths,
HTTP verbs, query-parameter names and response field names all come from the `HttpClient`
service classes and Angular templates in that file.

No live calls were made to `api.dragonfi.ph` to capture sample payloads, and no endpoint
probing/scanning was performed. Response *field names* are therefore known, but **value
shapes, envelope wrappers and error bodies are not** — verify those per-endpoint before
relying on them.

## Base URLs

| Constant | Value |
| --- | --- |
| `ie_apiEndpoint` (v1) | `https://api.dragonfi.ph/api` |
| `ie_apiEndpointV2` (v2, current) | `https://api.dragonfi.ph/api/v2` |
| WebSocket / `baseUrl` | `wss://api.dragonfi.ph/` |

The SPA serves from `dragonfi.ph` via S3 + CloudFront with CSP
`connect-src 'self' https://*.dragonfi.ph wss://*.dragonfi.ph ...`.

Note `TradingView/1.0/GenerateClientTVToken` carries its own version segment, and the
lowercase `ie_` names above are the bundle's global constants (minifier-mangled), not
part of the public API surface.

## Auth

The bundle keeps a `T1.headers` / `T1.interceptors` pair. Reads of market data go through
an anonymous session first:

- `GET Authorization/GetAnonymousSession` — bootstrap anonymous session
- `POST Authorization/Login` — credentials
- `POST Authorization/RefreshToken` — refresh (`GET`/`POST` both present in bundle)
- `POST Authorization/Logout?isAutomatic=...`
- `POST Authenticate/ClientTradeToken` — separate trade-token exchange
- `GET Hermes/CheckTokenUploadGovId?Token=...` — one-time upload token

Bearer token is sent as `Authorization`. Two factor flows under `Clients/`
(`GetTotpQr`, `VerifyOtp`, `VerifySmsOtp`, `Enable2fa`, `resendcode`).

## Securities

Market/reference data. `stockCode` is the PSE ticker (e.g. `BPI`, `AC`, `TEL`).

| Endpoint | Notes |
| --- | --- |
| `GET Securities/GetPagedSecuritiesList` | `FilterBy`, `FilterValue`, `PageNum`, `PageSize`, `SortBy`, `Asc`, `isShowLogoPath` |
| `GET Securities/GetFilteredSecuritiesList` | `pageNum`, `pageSize`, `stockFilter`, `sortBy`, `asc` |
| `GET Securities/GetStockProfileList` | `isPreferredStock` |
| `GET Securities/GetStockProfile` | `stockCode` |
| `GET Securities/GetStockProfileOverview` | `stockCode` |
| `GET Securities/GetSecurityMetrics` | `stockCode` |
| `GET Securities/GetSecurityValuation` | `stockCode` |
| `GET Securities/GetStockFinancialStatements` | `stockCode` |
| `GET Securities/GetSecurityFinancialIndustry` | `stockCode` |
| `GET Securities/GetSecurityFinancialBusinessSegmentData` | `stockCode` |
| `GET Securities/GetSecurityFinancialNetForeignFlow` | `stockCode` |
| `GET Securities/GetSecuritiesDividendHistory` | (no explicit params) |
| `GET Securities/GetEventsById` | `id` |
| `GET Securities/GetSectorsIndustries` | sector/industry taxonomy |
| `GET Securities/GetSectorById` | `id` |
| `GET Securities/GetIndustryById` | `id` |

### Security / security-metrics fields

Harvested from `security.*` template bindings:

`stockCode`, `companyName`, `description`, `logoPath`, `website`, `websiteLink`,
`price`, `currentValue`, `change`, `changePercent`,
`dayHighPrice`, `dayLowPrice`, `dayVolume`, `averageVolume20`,
`weekHigh52`, `weekLow52`, `lastTradeTime`, `isMarketOpen`,
`sharesOutstanding`, `sharesFloat`, `dividendYield`,
`sectorId`, `sectorName`, `industryId`, `industryName`, `isPERA`, `relatedStocks`.

Sorting/filtering uses `FilterBy`/`SortBy` on the list endpoints; `isPERA` distinguishes
PERA-eligible securities from the ordinary list.

## Funds

Mutual-fund / UITF surface. Fund identity is `fundCode`.

| Endpoint | Notes |
| --- | --- |
| `GET Fund/GetFundPagedList` | paginated fund list |
| `GET Fund/GetFund` | single fund |
| `GET Fund/GetFundCategories` | |
| `GET Fund/GetFundManagers` | |
| `GET Fund/GetFundRiskClassifications` | drives investor risk profile |
| `GET Fund/GetFundQuestions` | risk-assessment questionnaire |
| `GET Fund/GetFundScheduleFrequencies` | auto-invest frequencies |
| `GET Fund/GetFundNAVPU` | `fundCode`, `dateRange` |
| `GET Fund/GetFundAUM` | `fundCode`, `dateRange` |
| `GET Fund/GetRelatedFunds` | |
| `GET Fund/GetNextInstallmentDate` | |
| `GET Fund/CheckEarlyRedemptionWarning` | pre-redemption gate |
| `GET Fund/GetPagedFundAdjustmentList` | fund switching / adjustments |
| `GET Fund/GetFundPosition` / `GetFundPositionPagedList` | holdings |
| `GET Fund/GetFundOrder` / `GetFundOrderPagedList` | order history |
| `GET Fund/GetFundAutoInvestOrder` / `GetFundAutoInvestPagedList` | auto-invest orders |
| `GET Fund/GetFundScheduledOrder` / `GetFundScheduledOrderPagedList` | scheduled orders (`ScheduledOrderId`) |
| `GET Fund/GetClientRiskProfile` / `GetClientRiskAssessment` | |
| `POST Fund/CreateClientRiskAssessment` | |
| `POST Fund/CreateFundSingleOrder` | buy/sell single order |
| `POST Fund/CreateFundAutoInvestOrder` | recurring order |
| `PUT Fund/CancelFundSingleOrder` | |
| `PUT Fund/CancelFundAutoInvestOrder` | |

NAVPU and AUM share the identical parameter pair, built as
`HttpParams.set("fundCode", …).set("dateRange", …)`. Range-based endpoints elsewhere in
the bundle use `FromDate`/`ToDate`, and dividend screens use
`DividendAmountFrom`/`DividendAmountTo`, `PaymentDateFrom`/`PaymentDateTo`, `IsPaid`.

### Fund order request fields

From the order component state object:

`side`, `amountToBuy`, `amountToSell`, `sellEntireInvestmentChecked`,
`initialAmount`, `recurringAmount`, `scheduleFrequency`, `fundCode`,
`riskClassificationId`, `orderId`, `orderType`, `isNextTradingDayOrder`,
`accountCode`, `currentDate`.

### Fund position / holdings fields

From position and order tables (`currentNAVPU` is a sortable column):

`fundCode`, `unit`, `precision`, `currentNAVPU`, `avgPrice`, `marketValue`,
`totalCost`, `dayChange`, `orderType`, `orderStatus`, `settlementDate`, `side`,
`accountCode`, `distribution`, `channel`, `status`.

Sorting/filter vocabulary reused across these tables: `orderSide`/`Side`,
`orderStatus`, `orderSelectedMonth`, `orderSelectedStatus`, `orderFilterAutoInvestChecked`,
`PageNum`, `PageSize`, `SortBy`, `Asc`.

## Related trading surfaces

- **Orders** — `GET Orders/CalculateInvestmentFees`, `GET Orders/GetOrderBookRestrictionsMultiple`
- **Portfolios** — `GET Portfolios/GetPortfolio?PortfolioId=`,
  `GetPortfolioPagedList`, `GetPortfolioOrdersPagedList`, `CheckPortfolioOrder`,
  `PUT CalculateInvestmentFeesMultiple`, `PUT CalculatePortfolioPricePerSymbol`,
  `POST CreatePortfolioOrder`, `PUT ModifyPortfolioOrder`
- **IPO / SRO** — `POST IPO/CreateSubscription`, `POST IPO/CancelSubscription`,
  `GET IPO/GetIPOSubscription`, `GET IPO/GetIPOViewCalendar`,
  `POST Transactions/CreateIPOSubscription`, `GET Transactions/CreateSROSubscription`,
  `Transactions/GetIPORequests`, `GetSRORequests`, `GetIPOSubscription`, `GetSROSubscription`
  (params `AccountCode`, `RefRequestHdrId`, `RequestedNumberOfShares`, `PageNum`, `PageSize`, `SortBy`, `Asc`)
- **MarketPulse** — `GetMarketPulse`, `GetMBMarketData`, `GetHeatMap`,
  `GetAdvancesDeclines`, `GetAdvancesDeclinesDtl`, `GetMostActive`, `GetNear52Week`,
  `GetCrossed52Week`, `GetNetForeign`, `GetKeyEconomicIndicator`, `GetMarketPulseReels`
  (most take `isPSEI`/`IsPSEI`; PERA variants take `isPera`)
- **PERA** — `GET PERA/GetPERAQuestions`, `GetPERAWithdrawalReasons`,
  `PERAOFWDocumentTypeLookUp`, `POST PERA/CreatePERAClientRiskAssessment`
- **Dividends** — `GET Transactions/GetDividendHistory`, `GetDividendScreener`

## Conventions

- Names are ASP.NET Core controller/action style: PascalCase controller, PascalCase verb
  (`Get…`, `Create…`, `Cancel…`, `Calculate…`, `Check…`).
- Path casing is **not** uniform (`ClientProfile/SaveEmployeeInformation` vs
  `ClientProfile/GetBankAccountName`); match the casing exactly.
- Paged endpoints consistently use `PageNum`/`PageSize`/`SortBy`/`Asc`, but some are
  lowercase (`pageNum`, `pageSize`, `sortBy`, `asc`) — e.g. `GetFilteredSecuritiesList`.
- `GET` endpoints that mutate are legacy leftovers (`Fund/GetFundAUM` verb mapping is
  clean here, but `Portfolios/CheckPortfolioOrder` and several `Get…` calls are POST).
- `IsPaged` and `isShowLogoPath` are camel/lower-hyphen outliers against the PascalCase default.

## Caveats

- The bundle is a **build snapshot** (hash `167abae13588c7dd`). Paths drift between deploys;
  treat this as a map, not a contract.
- Verb assignments were inferred by proximity to `this.http.<verb>(`. Two endpoints were
  ambiguous and hand-resolved; treat verbs on the sensitive `post`/`put` order endpoints
  as high-confidence but still verify.
- No endpoint here is documented or supported by DragonFi. Use is subject to their terms
  of service, and authenticated endpoints belong to their infrastructure — keep traffic
  minimal and rate yourself.
- This is a fintech. Only the anonymous market-data reads (`Securities/*` lists,
  `MarketPulse/*`, `Fund/GetFundPagedList`) are appropriate for public tooling; anything
  touching `ClientProfile`, `Clients`, `Transactions`, `Hermes` or order placement needs
  your own authenticated account.

## Full endpoint index

234 endpoints, extracted mechanically from the bundle and grouped by controller.

### Authenticate

- `{post} Authenticate/ClientTradeToken`

### Authorization

- `{get} Authorization/GetAnonymousSession`
- `{post} Authorization/Login`
- `{post} Authorization/Logout?isAutomatic={...}`
- `{post} Authorization/RefreshToken`

### Banks

- `{get} Banks/BrankasCheckOut`
- `{get} Banks/GetBrankasBanks`

### Blogs

- `{get} Blogs/GetBeforeTheBellBanner`
- `{get} Blogs/GetBlog?id={...}`
- `{get} Blogs/GetBlogCategories`
- `{get} Blogs/GetBlogsPagedList`
- `{get} Blogs/GetInvestingClubArticle`
- `{get} Blogs/GetInvestingClubBlogsPagedList`
- `{get} Blogs/GetInvestingClubCategories`
- `{get} Blogs/GetInvestingClubDividendHistory`
- `{get} Blogs/GetInvestingClubFundPositions`
- `{get} Blogs/GetInvestingClubList`
- `{get} Blogs/GetInvestingClubPerformance`
- `{get} Blogs/GetInvestingClubRelatedArticles`
- `{get} Blogs/GetInvestingClubStockPositions`
- `{put} Blogs/GetInvestingClubSubscription`
- `{get} Blogs/GetInvestingClubTransactions`
- `{get} Blogs/GetInvestorsCornerList`
- `{get} Blogs/GetInvestorsCornerWhatsNew`
- `{get} Blogs/GetRelatedBlogs?BlogId={...}`
- `{get} Blogs/GetResearchBlogsById`
- `{get} Blogs/GetResearchBlogsPagedList`
- `{get} Blogs/GetResearchCategories`
- `{get} Blogs/GetResearchRelatedBlogs`
- `{get} Blogs/GetResearchStockCoverage`
- `{put} Blogs/UpdateInvestingClubSubscription`

### ClientProfile

- `{put} ClientProfile/DeleteClientBankInfo?clientBankInfoId={...}`
- `{get} ClientProfile/GetBankAccountName`
- `{get} ClientProfile/GetClientAccounts`
- `{get} ClientProfile/GetClientAccounts?isShowMetrics=false`
- `{get} ClientProfile/GetClientBankInfo`
- `{get} ClientProfile/GetClientProfile`
- `{get} ClientProfile/GetClientReferralCode`
- `{get} ClientProfile/GetEquityMetrics`
- `{get} ClientProfile/GetSecondaryProfileList`
- `{put} ClientProfile/PostClientBankInfo`
- `{get} ClientProfile/SaveEmployeeInformation`
- `{put} ClientProfile/SwitchAccount`
- `{get} ClientProfile/UpdateClientAccount`
- `{post} ClientProfile/UpdateClientAccountNoITF`
- `{put} ClientProfile/UpdateClientPersonalInfo`

### ClientRegistrationProfile

- `{get} ClientRegistrationProfile/ClientProfileCreateRequest`
- `{put} ClientRegistrationProfile/CompleteAccount`
- `{put} ClientRegistrationProfile/CompleteProfile`
- `{get} ClientRegistrationProfile/CreateProfile`
- `{put} ClientRegistrationProfile/DeleteAccount`
- `{get} ClientRegistrationProfile/EvaluatePERAClientEligibility`
- `{get} ClientRegistrationProfile/GetAccountStepper`
- `{get} ClientRegistrationProfile/GetPERAClientEligibility`
- `{get} ClientRegistrationProfile/GetProfile`
- `{get} ClientRegistrationProfile/GetRegistrationInfo`
- `{get} ClientRegistrationProfile/ResetAccountStepper`
- `{put} ClientRegistrationProfile/RestartProfile`
- `{post} ClientRegistrationProfile/SaveITF`
- `{put} ClientRegistrationProfile/SaveProfile`
- `{get} ClientRegistrationProfile/UploadFile`
- `{get} ClientRegistrationProfile/UploadRegPhotos`
- `{post} ClientRegistrationProfile/ValidateCitizenship`
- `{post} ClientRegistrationProfile/ValidateTIN`
- `{get} ClientRegistrationProfile/VerifyProfile`

### Clients

- `{post} Clients/CheckLoginToken`
- `{post} Clients/Enable2fa`
- `{post} Clients/ForgotPassword`
- `{get} Clients/GetAvailable2Fa?emailAddress=${encodeURIComponent`
- `{get} Clients/GetSecurityDetails`
- `{post} Clients/GetTotpQr`
- `{post} Clients/Login/SendEmailOtp`
- `{post} Clients/Login/VerifyEmailOtp`
- `{get} Clients/Register`
- `{put} Clients/ResendVerificationCodeByEmail?emailAddress={...}`
- `{post} Clients/ResetPassword`
- `{post} Clients/SendContactEmailOtp`
- `{post} Clients/SendEmailOtp`
- `{post} Clients/SendSmsOtp`
- `{get} Clients/UpdateMfa`
- `{put} Clients/Verify`
- `{post} Clients/VerifyContactEmailOtp`
- `{post} Clients/VerifyEmailOtp`
- `{post} Clients/VerifyOtp`
- `{post} Clients/VerifySmsOtp`
- `{post} Clients/VerifyTotp`
- `{get} Clients/resendVerificationCode?expiredCode={...}`
- `{get} Clients/resendcode`

### Dashboard

- `{get} Dashboard/GetDxSession`
- `{post} Dashboard/GetIsAcceptingRegistration`
- `{get} Dashboard/GetSessionsList`
- `{get} Dashboard/GetSoa`
- `{get} Dashboard/GetTradeCalendarList`
- `{get} Dashboard/KycCheckWorkFlowDetails?workFlowExecutionId={...}`
- `{get} Dashboard/KycInitiate`
- `{get} Dashboard/ViewAccountTransactions?accountCode={...}&isMonthly={...}`
- `{get} Dashboard/ViewAccountTransactionsByDuration?accountCode={...}&isMonthly={...}`
- `{get} Dashboard/ViewAnnouncementList`
- `{get} Dashboard/ViewCalendarList`
- `{get} Dashboard/ViewMarketMovers?isIndex={...}`
- `{get} Dashboard/ViewPublicCalendarList?limitCount={...}`

### Employer

- `{get} Employer/GetEmployerById`
- `{get} Employer/GetEmployerPagedList`

### ForgotPassword

- `{post} ForgotPassword/ChangePassword`
- `{get} ForgotPassword/Initialize`
- `{post} ForgotPassword/SecondaryVerification`
- `{post} ForgotPassword/ValidateSecondaryVerification`
- `{post} ForgotPassword/Verify`

### Fund

- `{put} Fund/CancelFundAutoInvestOrder`
- `{put} Fund/CancelFundSingleOrder`
- `{get} Fund/CheckEarlyRedemptionWarning`
- `{post} Fund/CreateClientRiskAssessment`
- `{post} Fund/CreateFundAutoInvestOrder`
- `{post} Fund/CreateFundSingleOrder`
- `{get} Fund/GetClientRiskAssessment`
- `{get} Fund/GetClientRiskProfile`
- `{get} Fund/GetFund`
- `{get} Fund/GetFundAUM`
- `{get} Fund/GetFundAutoInvestOrder`
- `{get} Fund/GetFundAutoInvestPagedList`
- `{get} Fund/GetFundCategories`
- `{get} Fund/GetFundManagers`
- `{get} Fund/GetFundNAVPU`
- `{get} Fund/GetFundOrder`
- `{get} Fund/GetFundOrderPagedList`
- `{get} Fund/GetFundPagedList`
- `{get} Fund/GetFundPosition`
- `{get} Fund/GetFundPositionPagedList`
- `{get} Fund/GetFundQuestions`
- `{get} Fund/GetFundRiskClassifications`
- `{get} Fund/GetFundScheduleFrequencies`
- `{get} Fund/GetFundScheduledOrder`
- `{get} Fund/GetFundScheduledOrderPagedList`
- `{get} Fund/GetNextInstallmentDate`
- `{get} Fund/GetPagedFundAdjustmentList`
- `{get} Fund/GetRelatedFunds`

### Hermes

- `{put} Hermes/CheckTokenUploadGovId?Token={...}`
- `{get} Hermes/GetRegProfileSnapshot`
- `{put} Hermes/UploadGovernmentIdentification`

### IPO

- `{post} IPO/CancelSubscription`
- `{post} IPO/CreateSubscription`
- `{get} IPO/GetIPOSubscription`
- `{get} IPO/GetIPOViewCalendar`

### Lookups

- `{get} Lookups/GetAdjustmentTypes`
- `{get} Lookups/GetAvatars`
- `{get} Lookups/GetBankLookups`
- `{get} Lookups/GetCities?provinceId={...}`
- `{get} Lookups/GetCountries`
- `{put} Lookups/GetIdTypes`
- `{get} Lookups/GetLookups`
- `{get} Lookups/GetPlanTypes`
- `{get} Lookups/GetProvinces?regionId={...}`
- `{get} Lookups/GetRegions?countryId={...}`
- `{get} Lookups/GetTowns?cityId={...}`

### MarketPulse

- `{get} MarketPulse/GetAdvancesDeclines?isPSEI={...}`
- `{get} MarketPulse/GetAdvancesDeclinesDtl?isPSEI={...}`
- `{get} MarketPulse/GetCrossed52Week?IsPSEI={...}&PercentId={...}&IsHigh={...}`
- `{get} MarketPulse/GetHeatMap?isPSEI={...}`
- `{get} MarketPulse/GetKeyEconomicIndicator?month={...}&year={...}`
- `{get} MarketPulse/GetMBMarketData`
- `{get} MarketPulse/GetMarketPulse`
- `{get} MarketPulse/GetMarketPulseReels?limitCount={...}`
- `{get} MarketPulse/GetMostActive?IsPSEI={...}&Size={...}&isPera={...}`
- `{get} MarketPulse/GetNear52Week?IsPSEI={...}&PercentId={...}&IsHigh={...}`
- `{get} MarketPulse/GetNetForeign`

### MyMoney

- `{put} MyMoney/CancelTransferRequest`
- `{put} MyMoney/CancelWithdrawalRequest?requestHdrId={...}`
- `{put} MyMoney/CreateWithdrawalRequest`
- `{get} MyMoney/DepositRequestList`
- `{get} MyMoney/FeeBreakDown`
- `{post} MyMoney/Transfer`
- `{get} MyMoney/TransferEligibleAccounts`
- `{get} MyMoney/TransferRequestList`
- `{get} MyMoney/WithdrawalRequestList`

### News

- `{get} News/GetDisclosures`
- `{get} News/GetNews`
- `{get} News/GetNews?PageNum={...}&PageSize={...}&isShowPortfolioNews={...}&StockCode={...}&SortBy={...}&Asc=false`
- `{get} News/GetNewsByStockId?SortBy=${t.sortBy}&Asc=${t.asc}&PageNum=${t.pageNum}&PageSize=${t.pageSize}&stockId=${t.stockId}`
- `{get} News/GetPortfolioNews?PageNum={...}&PageSize={...}&StockCode={...}&SortBy={...}&Asc=false`

### Orders

- `{get} Orders/CalculateInvestmentFees`
- `{get} Orders/GetOrderBookRestrictionsMultiple`

### PERA

- `{put} PERA/CancelPERAOFW`
- `{get} PERA/CheckPERAWithdrawalEligibility`
- `{post} PERA/CreatePERAClientRiskAssessment`
- `{get} PERA/GetPERAClientRiskAssessment`
- `{get} PERA/GetPERAContribution`
- `{get} PERA/GetPERAOFWHistory`
- `{get} PERA/GetPERAOFWStatus`
- `{get} PERA/GetPERAQuestions`
- `{get} PERA/GetPERAWithdrawalReasons`
- `{get} PERA/PERAOFWDocumentTypeLookUp`
- `{post} PERA/PERAOFWDocumentUpload`

### Portfolios

- `{put} Portfolios/CalculateInvestmentFeesMultiple`
- `{put} Portfolios/CalculatePortfolioPricePerSymbol`
- `{get} Portfolios/CheckPortfolioOrder?PortfolioId={...}`
- `{post} Portfolios/CreatePortfolioOrder`
- `{get} Portfolios/GetPortfolio?PortfolioId={...}`
- `{get} Portfolios/GetPortfolioOrdersPagedList`
- `{get} Portfolios/GetPortfolioPagedList`
- `{put} Portfolios/ModifyPortfolioOrder`

### Securities

- `{get} Securities/GetEventsById?id={...}`
- `{get} Securities/GetFilteredSecuritiesList?pageNum={...}&pageSize={...}&stockFilter={...}&sortBy={...}&asc={...}`
- `{get} Securities/GetIndustryById?id={...}`
- `{get} Securities/GetPagedSecuritiesList?FilterBy={...}&FilterValue={...}&PageNum={...}&PageSize={...}&SortBy={...}&Asc=true&isShowLogoPath=true`
- `{get} Securities/GetSectorById?id={...}`
- `{get} Securities/GetSectorsIndustries`
- `{get} Securities/GetSecuritiesDividendHistory`
- `{get} Securities/GetSecurityFinancialBusinessSegmentData?stockCode={...}`
- `{get} Securities/GetSecurityFinancialIndustry?stockCode={...}`
- `{get} Securities/GetSecurityFinancialNetForeignFlow?stockCode={...}`
- `{get} Securities/GetSecurityMetrics?stockCode={...}`
- `{get} Securities/GetSecurityValuation?stockCode={...}`
- `{get} Securities/GetStockFinancialStatements?stockCode={...}`
- `{get} Securities/GetStockProfile?stockCode={...}`
- `{get} Securities/GetStockProfileList?isPreferredStock={...}`
- `{get} Securities/GetStockProfileOverview?stockCode={...}`

### Themes

- `{get} Themes/GetPagedThemesList?PageNum=${t.pageNum}&PageSize=${t.pageSize}&SortBy=${t.sortBy}&Asc=${t.asc}&FilterBy=${t.filterBy}&FilterValue=${t.filterValue}`
- `{get} Themes/GetThemeById?id={...}`
- `{get} Themes/GetThemesList`
- `{get} Themes/getOtherThemes?themesId={...}`

### TradingView

- `{get} TradingView/1.0/GenerateClientTVToken`

### Transactions

- `{post} Transactions/CancelSubscription?requestHdrId={...}`
- `{post} Transactions/CreateIPOSubscription?AccountCode=${t.accountCode}&RefRequestHdrId=${t.refRequestHdrId}&RequestedNumberOfShares=${t.noOfShares}`
- `{get} Transactions/CreateSROSubscription?AccountCode=${t.accountCode}&RefRequestHdrId=${t.refRequestHdrId}&RequestedNumberOfShares=${t.noOfShares}`
- `{get} Transactions/GetDividendHistory`
- `{get} Transactions/GetDividendScreener`
- `{get} Transactions/GetIPORequests`
- `{get} Transactions/GetIPOSubscription?PageNum=${t.pageNum}&PageSize=${t.pageSize}&SortBy=${t.sortBy}&Asc=${t.asc}&AccountCode=${t.accountCode}`
- `{get} Transactions/GetSRORequests`
- `{get} Transactions/GetSROSubscription?PageNum=${t.pageNum}&PageSize=${t.pageSize}&SortBy=${t.sortBy}&Asc=${t.asc}&AccountCode=${t.accountCode}`
- `{put} Transactions/GetStockIPOByHdrId?requestHdrId={...}`
- `{get} Transactions/GetStockSROByHdrId?requestHdrId={...}`

### UPay

- `{get} UPay/UPayGenerateDepositUrl`

### Utility

- `{get} Utility/UploadFiles`
