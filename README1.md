<!-- TRINITY MODULES -->
<h1 align="center">Sharepoint-Ingestion framework Implementation using ADF Implementation</h1>

### Setup ADF Pipeline

- Follow steps in https://learn.microsoft.com/en-us/azure/data-factory/connector-sharepoint-online-list?tabs=data-factory#prerequisites to setup service principal authentication with sharepoint

- Follow Steps in https://learn.microsoft.com/en-us/azure/data-factory/connector-sharepoint-online-list?tabs=data-factory#create-a-linked-service-to-a-sharepoint-online-list-using-ui to create Linked Service to Sharepoint Online

- If this error occurred : Failed to get metadata of odata service, please check if service url and credential is correct and your application has permission to the resource. Expected status code: 200, actual status code: Unauthorized, response is : {"error":"invalid_request","error_description":"Token type is not allowed."}.
Follow these steps in https://learn.microsoft.com/en-us/azure/data-factory/connector-troubleshoot-sharepoint-online-list#connection-failed-after-granting-permission-in-sharepoint-online-list to enable ACS.

Example If the sharepoint primary domain name is `M365x33777003.onmicrosoft.com` then tenant name would be `M365x33777003`
1. Connect-SPOService -Url https://`M365x33777003`-admin.sharepoint.com/
2. Set-SPOTenant -DisableCustomAppAuthentication $false

- Import pipeline file to ADF using `Pipelines > Import from pipeline template`
![alt text](./images/ADFSharePoint1.png)

and select `PL_DynamicSharepointFullLoad.zip` 

![alt text](./images/ADFSharePoint2.png)

1. Select Linked Service to SharePoint Online created in previous step

2. Create Linked Service to `HTTP Connection` (this is required to Copy files from Sharepoint)

Base URL : https://`[Sharepoint Domain Name]`/sites/`[Site Name]`/_api/web/ . Replace with your sharepoint domain name and site name.

Authentication: Anonymous

![alt text](./images/ADFSharePoint3.png)

3. Create Linked Service to Azure Blob Storage using storage key

![alt text](./images/ADFSharePoint4.png)

- Once Linked Services are setup, click `Use this template'` to create pipeline

- Make Configuration changes to Datasets (Under `Datasets` menu)
1. `_HttpConn_DS2`: In `Relative URL` 
 @concat('GetFileByServerRelativeUrl(%27/sites/`Site-Name`/Shared%20Documents/',dataset().filename,'%27)/$value') Replace `Site-Name` with your sitename

 2. `_Binary_DS2`: In `File Path` replace `test_storage` with your storage name

- Make configuration changes to Pipeline Activities
`ACT_GEN_WEB_GetBearerToken `inside For Each Loop: 
1. Body: grant_type=client_credentials&client_id=[Client-ID]@[Tenant-ID]&client_secret=[Client-Secret]&resource=00000003-0000-0ff1-ce00-000000000000/[Tenant-Name].sharepoint.com@[Tenant-ID]. 
Replace the client ID (application ID), client secret (application key), tenant ID of Service Principal and tenant name (of the SharePoint tenant).

- Run the ADF Pipeline using `Add Trigger` > `Trigger Now` or create trigger schedule for pipeline https://learn.microsoft.com/en-us/azure/data-factory/how-to-create-schedule-trigger?tabs=data-factory