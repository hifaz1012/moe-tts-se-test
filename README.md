<!-- TRINITY MODULES -->
<h1 align="center">PostgresSQL DB-Ingestion framework Implementation using ADF Implementation</h3>

<!-- ABOUT THE PROJECT -->
## About The Module
The ingestion framework implemented using ADF is divided into below 5 independent pipelines. These pipelines are designed to be independent so that these can be executed separately. Please note that the Control DB implementation is PostgreSQLDB. The source for the pipelines support PostgreSQLDB and Azure Storage Blob .

![Pipeline](./images/PostgresqlPipeline.png)

1. **Populate Metadata Table** - This pipeline is used to create and populate metadata in control table.
It is also used to create Audit table.
![PopulateMetadataTable](./images/PG_PopulateMetadataTable.png)


2. **DynamicIngestionPipelineFullLoad** - This pipeline is used for full load to Data Lake. Currently the pipeline supports Blob and DB. This will invoke auditing and mail notification incase of success or failure. Currently this is implemented for Blob & PostgreSQL DB copy.

![DynamicIngestionPipelineFullLoad](./images/PG_DynamicIngestionPipelineFullLoad.png)

3. **DynamicIngestionPipelineIncremental** - This pipeline is used for incremental load to Datalake. This will invoke auditing and mail notification incase of success or failure. Currently this is implemented for Blob & SQLServer DB copy.

![DynamicIngestionPipelineIncremental](./images/PL_DynamicIngestionPipelineIncremental.png)

4. **Auditing** - This pipeline is used for the information related to pipeline execution. This is implemented using Azure function activity which inserts data into PostgreSQL DB. This pipeline consists of parameters which needs to be populated by the calling pipeline.

![Auditing](./images/PL_Auditing.png)

5. **SendEmailNotification** -  This pipeline is used to send email notification in case of success and failure. It consists of conditional web activity based on success or failure notifications.Please refer [Mail Functionality](/01-METADATA-DRIVEN-DATA-INGESTION-FRAMEWORK/Mail-Functionality) for more details.

![SendEmailNotification](./images/PL_SendEmailNotification.png)

## Key Contributors
RK Iyer - raiy@microsoft.com
<br>
Winnie Li - winnieli@microsoft.com
<!-- GETTING STARTED -->
## Getting Started
# Implementation Pre-requisites
1. Create an ADF instance in Azure Portal. You may follow instructions here: https://learn.microsoft.com/en-us/azure/data-factory/quickstart-create-data-factory
2. Create a control table using below script. Note - This has been tested in PostgreSQL DB.
Please note that you can also run the Populate Metadata Table which creates the control table before populating the same.

 ```
CREATE TABLE control_table(
source_type VARCHAR(20) NOT NULL, -- e.g. Blob, DB
source_container_name VARCHAR(50),
source_folder_path VARCHAR(100),
source_database_name VARCHAR(100),
source_schema_name VARCHAR(50),
source_table_name VARCHAR(100),
source_column_list VARCHAR(1000),  -- Selected column in case of PII columns (applicable for both full & Incr), data types not supported needs to be explicitly supported
source_watermark_column VARCHAR(100),
source_cutoff_time TIMESTAMP, --source_watermark_column < source_cutoff_time 
target_container_name VARCHAR(50) NOT NULL,
target_folder_path VARCHAR(100) NOT NULL,
load_type VARCHAR(100) NOT NULL, --(Full,incr)	
enable_flag BOOLEAN NOT NULL DeFAULT TRUE
);
 ```

3. Populate control table by running Populate Metadata Table pipeline.Update other fields based on requirement.
4. Create an audit table for auditing purpose. This stored procedure needs to be created incase "Stored Procedure" activity is used in ADF. Note: This table can grow significantly over the period of time so this needs to be managed by purging and maintaining the table at periodic interval.
Please note that you can also run the Populate Metadata Table which creates the audit table.

  ```
CREATE TABLE audit_table (
source_type VARCHAR(20) NOT NULL,
event_run_id VARCHAR(50) NOT NULL,  -- Incase of DB Job Run ID , Incase of ADF Pipeline Run ID
event_activity_run_id VARCHAR(50),  -- Incase of DB NA, Incase of ADF -Activity ID
item_name VARCHAR(150) NOT NULL, -- Table Name incase of DB Ingestion, Container + file Name
data_read VARCHAR(50) NOT NULL, -- Size in KB
data_written VARCHAR(50) NOT NULL, -- Size in KB
files_read INT,
files_written INT,
rows_read INT,
rows_written INT,
data_consistency_verification VARCHAR(50), --Incase of DB NA
copy_duration VARCHAR(20) NOT NULL,
event_start_time timestamp NOT NULL, -- pipeline trigger start time
event_end_time timestamp NOT NULL,
source_cutoff_time timestamp, -- this value will be same as initial load cutoff ,for incremental run it will be the incremental pipeline execution time
load_type VARCHAR(100) NOT NULL, --(full,incr load) 
status VARCHAR(20) NOT NULL,
event_triggered_by VARCHAR(20) NOT NULL, --(manual ,scheduled)
error_details VARCHAR(1500)	
);

 ```

5. We can use Azure function activity to insert data to audit_table.
   Create a Java function on HttpTrigger. Refer [Java Function on VS Code](https://learn.microsoft.com/en-us/azure/azure-functions/create-first-function-vs-code-java)
  ```
package com.function;

import com.microsoft.azure.functions.ExecutionContext;
import com.microsoft.azure.functions.HttpMethod;
import com.microsoft.azure.functions.HttpRequestMessage;
import com.microsoft.azure.functions.HttpResponseMessage;
import com.microsoft.azure.functions.HttpStatus;
import com.microsoft.azure.functions.annotation.AuthorizationLevel;
import com.microsoft.azure.functions.annotation.FunctionName;
import com.microsoft.azure.functions.annotation.HttpTrigger;
import java.util.Optional;

import org.json.simple.JSONObject;
import org.json.simple.parser.JSONParser;
import org.json.simple.parser.ParseException;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.text.SimpleDateFormat;

/**
* Azure Functions with HTTP Trigger for parsing Auditing Data & pushing it into PostgreSQL DB.
*/
public class Function {
  /**
   * This function listens at HTTP endpoint and captures the auditing details in PostgreSQL DB.
   * @throws ParseException
   * @throws java.text.ParseException
   */
  @FunctionName("captureAuditDetailInPostgreSQL")
  public HttpResponseMessage run(
          @HttpTrigger(name = "req", methods = { HttpMethod.GET,
                  HttpMethod.POST }, authLevel = AuthorizationLevel.ANONYMOUS) HttpRequestMessage<Optional<String>> request,
          final ExecutionContext context) throws ParseException, java.text.ParseException {
      context.getLogger().info("Java HTTP trigger processed a request.");

      // Parse query parameter
      final String query = request.getQueryParameters().get("name");
      final String name = request.getBody().orElse(query);
      // Establish a connection to the database
      String url = "jdbc:postgresql://XXXServerName.postgres.database.azure.com:5432/XXXDBName";
      String user = "User Name";
      String password = "PASSWORD";

      // Using the JSON simple library parse the string into a json object
      JSONParser parse = new JSONParser();
      JSONObject data_obj = (JSONObject) parse.parse(name);

      try (Connection conn = DriverManager.getConnection(url, user, password)) {

          String sql = "INSERT INTO audit_table(source_type, event_run_id, event_activity_run_id, item_name, data_read, data_written, files_read, files_written, rows_read, rows_written, data_consistency_verification, copy_duration, event_start_time, event_end_time, source_cutoff_time, load_type, status, event_triggered_by, error_details) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
          PreparedStatement pstmt = conn.prepareStatement(sql);

          // Set the parameters of the PreparedStatement using the parsed JSON data

          // Set the parameters of the PreparedStatement using the parsed JSON data
          pstmt.setString(1,
                  data_obj.get("par_source_type") != null ? (String) data_obj.get("par_source_type") : null);
          pstmt.setString(2,
                  data_obj.get("par_event_run_id") != null ? (String) data_obj.get("par_event_run_id") : null);
          pstmt.setString(3,
                  data_obj.get("par_event_activity_run_id") != null
                          ? (String) data_obj.get("par_event_activity_run_id")
                          : null);
          pstmt.setString(4, data_obj.get("par_item_name") != null ? (String) data_obj.get("par_item_name") : null);
          pstmt.setString(5, data_obj.get("par_data_read") != null ? (String) data_obj.get("par_data_read") : null);
          pstmt.setString(6,
                  data_obj.get("par_data_written") != null ? (String) data_obj.get("par_data_written") : null);
          pstmt.setInt(7,
                  data_obj.get("par_files_read") != null ? ((Long) data_obj.get("par_files_read")).intValue() : 0);
          pstmt.setInt(8,
                  data_obj.get("par_files_written") != null ? ((Long) data_obj.get("par_files_written")).intValue()
                          : 0);
          pstmt.setInt(9,
                  data_obj.get("par_rows_read") != null ? ((Long) data_obj.get("par_rows_read")).intValue() : 0);
          pstmt.setInt(10,
                  data_obj.get("par_rows_written") != null ? ((Long) data_obj.get("par_rows_written")).intValue()
                          : 0);
          pstmt.setString(11,
                  data_obj.get("par_data_consistency_verification") != null
                          ? (String) data_obj.get("par_data_consistency_verification")
                          : null);
          pstmt.setString(12,
                  data_obj.get("par_copy_duration") != null ? (String) data_obj.get("par_copy_duration") : null);

          SimpleDateFormat dateFormat = new SimpleDateFormat("yyyy-MM-dd HH:mm:ss");
          pstmt.setTimestamp(13, data_obj.get("par_event_start_time") != null
                  ? new java.sql.Timestamp(dateFormat.parse((String) data_obj.get("par_event_start_time")).getTime())
                  : null);
          pstmt.setTimestamp(14, data_obj.get("par_event_end_time") != null
                  ? new java.sql.Timestamp(dateFormat.parse((String) data_obj.get("par_event_end_time")).getTime())
                  : null);
          pstmt.setTimestamp(15,
                  data_obj.get("par_source_cutoff_time") != null
                          ? new java.sql.Timestamp(
                                  dateFormat.parse((String) data_obj.get("par_source_cutoff_time")).getTime())
                          : null);

          pstmt.setString(16, data_obj.get("par_load_type") != null ? (String) data_obj.get("par_load_type") : null);
          pstmt.setString(17, data_obj.get("par_status") != null ? (String) data_obj.get("par_status") : null);
          pstmt.setString(18,
                  data_obj.get("par_event_triggered_by") != null ? (String) data_obj.get("par_event_triggered_by")
                          : null);
          pstmt.setString(19,
                  data_obj.get("par_error_details") != null ? (String) data_obj.get("par_error_details") : null);

          // Execute the PreparedStatement
          pstmt.executeUpdate();
      } catch (SQLException e) {
          throw new RuntimeException(e);
      }

      if (name == null) {
          return request.createResponseBuilder(HttpStatus.BAD_REQUEST)
                  .body("Please pass a name on the query string or in the request body").build();
      } else {
          return request.createResponseBuilder(HttpStatus.OK)
                  .body("SUCCESSFULLY INGESTED DATA INTO POSTGRESQL DB.")
                  .build();
      }
  }
}

 ```
6. In pom.xml & make sure below dependencies are added
   ```
            <dependency>
                <groupId>com.googlecode.json-simple</groupId>
                <artifactId>json-simple</artifactId>
                <version>1.1.1</version>
            </dependency>

            <dependency>
                <groupId>org.postgresql</groupId>
                <artifactId>postgresql</artifactId>
                <version>42.7.4</version>
            </dependency>
   ```
8. Set up prequisites for [Email Notification](/Lakehouse%20Implementation/data_ingestion/adf/Email%20Notification/README.md). The steps to creating a pipeline is just to show you how to set it up, delete the Email Notification pipeline once it's completed, as the pipeline will be imported again in a later step and the connection will need to be recreated there. 
9. In ADF, click on edit pipelines and import the Pipeline template by clicking on add. Select the zip file with the name "PL_DynamicIngestionPipelineFullLoad" and click import.
   
![Import pipeline](./images/ADFPipelineSQL1.png)

8. You will be prompted to add new Linked Services, for each, select the drop down and create a new Linked Service.
   For the first linked service, enter the details to connect to your SQL Database.
   For the second linked service, enter the details to connect to your SQL Server.
   For the third linked service, select your target Azure Blob Storage.
   Finally, click on Use This Template to load the pipeline into ADF
![Create linked services](./images/ADFPipelineSQL2.png)
9. You should see three pipelines imported into ADF now. Check they are loaded in and click on Publish. In the Email Notification pipeline, edit the settings as per the instructions in [Email Notification](/Lakehouse%20Implementation/data_ingestion/adf/Email%20Notification/README.md) to give it your custom URL. Publish again.
![Publish pipeline](./images/ADFPipelineSQL3.png)
10. Now using the same import steps as above, import in the zip file called "PL_DynamicIngestionPipelineIncremental", you can select the same linked services you created in step 8, after you click on "Use This Template" you will see it creating duplicates of the Auditing and Email Notification pipeline, but ignore it for now and do not delete it.

11. Follow the below video to go through the pipeline and change all PL_Auditing1 connections to PL_Auditing, and similarly for all PL_EmailNotification1 change it to PL_EmailNotification. After it is done, click on publish to ensure there are no errors, then deleted the duplicate pipelines PL_Auditing1 and PL_EmailNotification1. Click on publish again.

https://github.com/user-attachments/assets/c7e80978-1cac-4000-8efe-0e29fbe706fa


12. Your pipeline is ready to go! Click on Add trigger and then Trigger Now and then "OK" for the Full load pipeline to test the pipeline. You can view the status of your pipeline run in the monitoring tab. 
![Trigger pipeline](./images/ADFPipelineSQL5.png)
![Monitor pipeline](./images/ADFPipelineSQL6.png)
14. For File level Copy
       - Create KV - source/target
       - Create Linked Service - source/target
       - Create Datasets - source/target. The type for source will be binary and sink will be parquet so the source format will be copied to destination in parquet format.
15. For Database & table level
       - Create KV - source/target
       - Create Linked Service - source/target
       - Create Datasets - source/target. The sink will be parquet so the source format will be copied to destination in parquet format.

## Roadmap
NA
<!-- CONTRIBUTING -->
## Contributing
We welcome contributions from the community and encourage collaboration to enhance the modules of Trinity Framework further. If you have insights to share, please reach out to trinityframework@service.microsoft.com.
<!-- LICENSE -->
## License
Distributed under the MIT License. See `LICENSE.txt` for more information.
## Productionizing
This module/sample/utility is designed to be a starting point for your own production application, but you should do a thorough review of the security and performance before deploying to production. 
<!-- ACKNOWLEDGMENTS -->
## Acknowledgments
NA
