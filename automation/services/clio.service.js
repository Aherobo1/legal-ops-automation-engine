const axios = require("axios");
const FormData = require("form-data");
const config = require("../helpers/config");

const CLIO_API_BASE = "https://app.clio.com/api/v4";
const DOCUMENT_PROCESSOR_URL = "https://guil.manaknightdigital.com/process-document";
const WISETIME_API_URL = "https://wisetime.com/connect/api/tag/batch";
const WISETIME_API_KEY = config.getEnv("WISETIME_API_KEY");

// Firm users to exclude from tagging - these are internal staff, not clients
const FIRM_USERS_TO_EXCLUDE = [
  "Tim Guilmette",
  "Bryan Henderson",
  "Brent Quinn",
  "Phil Parnham",
  "Javier Trejo",
  "Erika Harris Fritz",
  "Nishka Malik",
  "William Salisbury",
  "William Cleveland",
  "Thomas Harms",
  "Thomas Wooldridge",
  "Jazmyne Josse",
  "Madeline Fitzgerald",
  "Courtney Cox",
  "Jenaih Thomas",
  "Stephanie Goularte",
  "Courtney C. Cox",
  "Phil Parham",
  "William K. Salisbury",
  "Madline Fitzgerald"
];
// const DOCUMENT_PROCESSOR_URL = "http://208.87.133.64:5000/process-document";

/**
 * Get access token from config or stored tokens
 * @returns {string} Access token
 */
function getAccessToken() {
  const envToken = config.getEnv("CLIO_ACCESS_TOKEN");
  if (envToken) return envToken;

  const tokens = config.loadTokens();
  return tokens?.access_token;
}

/**
 * Fetch full matter details from Clio API
 * @param {number} matterId - The matter ID
 * @returns {Promise<object>} - Full matter data
 */
async function fetchMatter(matterId) {
  const accessToken = getAccessToken();

  try {
    const fields = [
      "id",
      "etag",
      "number",
      "display_number",
      "custom_number",
      "description",
      "status",
      "location",
      "client_reference",
      "client_id",
      "billable",
      "open_date",
      "close_date",
      "created_at",
      "updated_at",
      "client{id,name,first_name,last_name,type,primary_email_address}",
      "practice_area{id,name,category,code}",
      "responsible_attorney{id,name,email}",
      "originating_attorney{id,name,email}",
      "responsible_staff{id,name,email}",
      "custom_field_values{id,field_name,value,custom_field}",
      "custom_field_set_associations{id,display_order}",
      "relationships{id,description}"
    ].join(",");

    const response = await axios.get(`${CLIO_API_BASE}/matters/${matterId}.json`, {
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json"
      },
      params: { fields }
    });

    return response.data.data;
  } catch (error) {
    console.error(`Failed to fetch matter ${matterId}:`, error.response?.data || error.message);
    throw error;
  }
}

/**
 * Fetch related contacts for a matter from Clio API
 * @param {number} matterId - The matter ID
 * @returns {Promise<Array>} - Array of related contact data
 */
async function fetchRelatedContacts(matterId) {
  const accessToken = getAccessToken();

  try {
    const fields = [
      "id",
      "contact_id",
      "name",
      "first_name",
      "last_name",
      "type",
      "is_matter_client",
      "primary_email_address",
      "primary_phone_number",
      "primary_address{street,city,province,postal_code,country}",
      "relationship{id,description}"
    ].join(",");

    const response = await axios.get(`${CLIO_API_BASE}/matters/${matterId}/related_contacts.json`, {
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json"
      },
      params: { fields }
    });

    return response.data.data || [];
  } catch (error) {
    console.error(`Failed to fetch related contacts for matter ${matterId}:`, error.response?.data || error.message);
    throw error;
  }
}

/**
 * Fetch contact details from Clio API
 * @param {number} contactId - The contact ID
 * @returns {Promise<object>} - Full contact data
 */
async function fetchContact(contactId) {
  const accessToken = getAccessToken();

  try {
    const fields = [
      "id",
      "name",
      "first_name",
      "last_name",
      "type",
      "primary_email_address",
      "secondary_email_address",
      "primary_phone_number",
      "secondary_phone_number",
      "email_addresses{id,address,name,primary}",
      "phone_numbers{id,number,name,primary}",
      "addresses{id,street,city,province,postal_code,country,name,primary}",
      "primary_address{street,city,province,postal_code,country}",
      "secondary_address{street,city,province,postal_code,country}"
    ].join(",");

    const response = await axios.get(`${CLIO_API_BASE}/contacts/${contactId}.json`, {
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json"
      },
      params: { fields }
    });

    return response.data.data;
  } catch (error) {
    console.error(`Failed to fetch contact ${contactId}:`, error.response?.data || error.message);
    throw error;
  }
}

/**
 * Check if a contact name matches a firm user (case-insensitive)
 * @param {string} name - Contact name to check
 * @returns {boolean} - True if the name matches a firm user
 */
function isFirmUser(name) {
  if (!name) return false;
  const normalizedName = name.trim().toLowerCase();
  return FIRM_USERS_TO_EXCLUDE.some((firmUser) => firmUser.toLowerCase() === normalizedName);
}

/**
 * Extract contact keywords (phone numbers, emails, addresses) from contact data
 * @param {object} contact - Contact data from Clio
 * @returns {Array<string>} - Array of keyword strings
 */
function extractContactKeywords(contact) {
  const keywords = [];

  // Extract phone numbers (Row 13)
  if (contact.primary_phone_number) {
    keywords.push(contact.primary_phone_number);
  }
  if (contact.secondary_phone_number) {
    keywords.push(contact.secondary_phone_number);
  }
  if (contact.phone_numbers && Array.isArray(contact.phone_numbers)) {
    for (const phone of contact.phone_numbers) {
      if (phone.number && !keywords.includes(phone.number)) {
        keywords.push(phone.number);
      }
    }
  }

  // Extract email addresses (Row 12)
  if (contact.primary_email_address) {
    keywords.push(contact.primary_email_address);
  }
  if (contact.secondary_email_address && contact.secondary_email_address !== contact.primary_email_address) {
    keywords.push(contact.secondary_email_address);
  }
  if (contact.email_addresses && Array.isArray(contact.email_addresses)) {
    for (const email of contact.email_addresses) {
      if (email.address && !keywords.includes(email.address)) {
        keywords.push(email.address);
      }
    }
  }

  // Extract addresses (Row 14)
  const formatAddress = (addr) => {
    if (!addr) return null;
    const parts = [addr.street, addr.city, addr.province, addr.postal_code, addr.country].filter(Boolean);
    return parts.length > 0 ? parts.join(", ") : null;
  };

  const primaryAddr = formatAddress(contact.primary_address);
  if (primaryAddr) {
    keywords.push(primaryAddr);
  }

  const secondaryAddr = formatAddress(contact.secondary_address);
  if (secondaryAddr && secondaryAddr !== primaryAddr) {
    keywords.push(secondaryAddr);
  }

  if (contact.addresses && Array.isArray(contact.addresses)) {
    for (const addr of contact.addresses) {
      const formatted = formatAddress(addr);
      if (formatted && !keywords.includes(formatted)) {
        keywords.push(formatted);
      }
    }
  }

  return keywords.filter((k) => k && k.length > 2);
}

/**
 * Build WiseTime tags from matter data
 * @param {object} matter - Full matter data from Clio
 * @param {object} clientContact - Optional pre-fetched client contact data
 * @returns {Array} - Array of WiseTime tag objects
 */
function buildWiseTimeTags(matter, clientContact = null) {
  const tags = [];

  console.log(`[buildWiseTimeTags] Building tags for matter ${matter.id} (${matter.display_number})`);

  // Main matter ID tag
  // NOTE: additionalKeywords intentionally EMPTY — matter.id is already the tag name.
  // Adding it as a keyword would cause WiseTime to match ALL other matters sharing
  // the same numeric ID in document filenames (e.g. "00001" cross-matching).
  tags.push({
    name: String(matter.id),
    description: `${matter.id} - ${matter.client?.name || "Unknown Client"} - ${matter.description || "No description"}`,
    externalId: `clio-matter-id-${matter.id}`,
    additionalKeywords: []
  });
  console.log(`[buildWiseTimeTags] Added: Main matter ID tag (${matter.id})`);

  // Client Name tag with contact info (phone, email, address) in keywords
  // NOTE: matter_id and display_number intentionally excluded from keywords —
  // they cause cross-matter matching. Only contact-specific identifiers go here.
  if (matter.client?.name) {
    const clientKeywords = [];

    // Add contact keywords if client contact data is available (Row 12, 13, 14)
    if (clientContact) {
      const contactKeywords = extractContactKeywords(clientContact);
      clientKeywords.push(...contactKeywords);
      console.log(`[buildWiseTimeTags] Added ${contactKeywords.length} contact keywords for client`);
    }

    tags.push({
      name: `${matter.client.name}`,
      description: matter.client.primary_email_address || "No email provided",
      externalId: `clio-matter-${matter.id}-client`,
      additionalKeywords: clientKeywords
    });
    console.log(`[buildWiseTimeTags] Added: Client tag (${matter.client.name})`);
  }

  // Display Number tag
  // if (matter.display_number) {
  //   tags.push({
  //     name: `${matter.display_number}`,
  //     description: matter.description || "No description",
  //     externalId: `clio-matter-${matter.id}-display-number`,
  //     additionalKeywords: [String(matter.id)]
  //   });
  //   console.log(`[buildWiseTimeTags] Added: Display Number tag (${matter.display_number})`);
  // }

  // Practice Area tag - REMOVED per client feedback (Row 11)
  // Practice area is not useful for time tracking purposes

  // Location tag - REMOVED per client feedback (Row 10)
  // Matter location is not useful for time tracking purposes

  // Client Reference tag
  if (matter.client_reference) {
    tags.push({
      name: `${matter.client_reference}`,
      description: "Client reference number",
      externalId: `clio-matter-${matter.id}-client-ref`,
      additionalKeywords: [String(matter.id)]
    });
    console.log(`[buildWiseTimeTags] Added: Client Reference tag (${matter.client_reference})`);
  }

  // Originating Attorney tag - REMOVED per client feedback (Row 7)
  // Internal firm attorneys should not have tags created for them

  // Responsible Attorney tag - REMOVED per client feedback (Row 7)
  // Internal firm attorneys should not have tags created for them

  // Responsible Staff tag - REMOVED per client feedback (Row 7)
  // Internal firm staff should not have tags created for them

  // Process relationships - create tags from description if meaningful
  // Note: Contact details require a separate API call to fetch
  if (matter.relationships && Array.isArray(matter.relationships)) {
    for (const rel of matter.relationships) {
      const desc = rel.description;
      if (!desc) continue;

      const descLower = desc.toLowerCase();

      // Create tags for specific relationship types based on description
      if (descLower.includes("opposing counsel") || descLower.includes("opposing attorney")) {
        tags.push({
          name: `${desc}`,
          description: `Relationship for matter ${matter.display_number}`,
          externalId: `clio-matter-${matter.id}-opp-counsel-${rel.id}`,
          additionalKeywords: [String(matter.id)]
        });
        console.log(`[buildWiseTimeTags] Added: Opposing Counsel tag (${desc})`);
      } else if (descLower.includes("defendant")) {
        tags.push({
          name: `${desc}`,
          description: `Defendant for matter ${matter.display_number}`,
          externalId: `clio-matter-${matter.id}-defendant-${rel.id}`,
          additionalKeywords: [String(matter.id)]
        });
        console.log(`[buildWiseTimeTags] Added: Defendant tag (${desc})`);
      } else if (descLower.includes("plaintiff")) {
        tags.push({
          name: `${desc}`,
          description: `Plaintiff for matter ${matter.display_number}`,
          externalId: `clio-matter-${matter.id}-plaintiff-${rel.id}`,
          additionalKeywords: [String(matter.id)]
        });
        console.log(`[buildWiseTimeTags] Added: Plaintiff tag (${desc})`);
      }
    }
  }

  console.log(`[buildWiseTimeTags] Total tags built: ${tags.length}`);
  console.log(`[buildWiseTimeTags] Tag names: ${tags.map((t) => t.name).join(", ")}`);

  return tags;
}

/**
 * Build WiseTime tags from related contacts
 * Creates one tag per contact with:
 * - name: contact name
 * - description: contact email
 * - keywords: email, phone, matter id
 * @param {Array} relatedContacts - Array of related contacts from Clio
 * @param {number} matterId - The matter ID
 * @param {string} matterDisplayNumber - The matter display number
 * @returns {Array} - Array of WiseTime tag objects
 */
function buildRelatedContactTags(relatedContacts, matterId, matterDisplayNumber) {
  const tags = [];

  console.log(`[buildRelatedContactTags] Building tags for ${relatedContacts.length} related contacts`);

  for (const contact of relatedContacts) {
    const contactId = contact.contact_id || contact.id;

    // Skip if this is the main matter client (already handled in buildWiseTimeTags)
    if (contact.is_matter_client) {
      console.log(`[buildRelatedContactTags] Skipping matter client: ${contact.name}`);
      continue;
    }

    // Skip if no name
    if (!contact.name) {
      console.log(`[buildRelatedContactTags] Skipping contact without name (id: ${contactId})`);
      continue;
    }

    // Skip if this is a firm user (internal staff should not have tags)
    if (isFirmUser(contact.name)) {
      console.log(`[buildRelatedContactTags] Skipping firm user: ${contact.name}`);
      continue;
    }

    // Build keywords array: only contact-specific identifiers (email, phone).
    // NOTE: matterId intentionally excluded — adding it as a keyword causes WiseTime
    // to match any document with that numeric ID in the filename across all matters.
    const keywords = [];
    if (contact.primary_email_address) {
      keywords.push(contact.primary_email_address);
    }
    if (contact.primary_phone_number) {
      keywords.push(contact.primary_phone_number);
    }

    tags.push({
      name: contact.name,
      description: contact.primary_email_address || "No email provided",
      externalId: `clio-matter-${matterId}-contact-${contactId}`,
      additionalKeywords: keywords.filter((k) => k && k.length > 2)
    });

    console.log(
      `[buildRelatedContactTags] Added: ${contact.name} (email: ${contact.primary_email_address || "N/A"}, phone: ${contact.primary_phone_number || "N/A"})`
    );
  }

  console.log(`[buildRelatedContactTags] Total contact tags built: ${tags.length}`);

  return tags;
}

/**
 * Send tags to WiseTime API
 * @param {Array} tags - Array of tag objects
 * @returns {Promise<object>} - WiseTime API response
 */
async function sendTagsToWiseTime(tags) {
  try {
    const response = await axios.post(
      WISETIME_API_URL,
      { tags },
      {
        headers: {
          "x-api-key": WISETIME_API_KEY,
          "Content-Type": "application/json"
        }
      }
    );

    console.log(`Successfully sent ${tags.length} tags to WiseTime`);
    return response.data;
  } catch (error) {
    console.error("Failed to send tags to WiseTime:", error.response?.data || error.message);
    throw error;
  }
}

/**
 * Fetch full document details from Clio API
 * @param {number} documentId - The document ID
 * @returns {Promise<object>} - Full document data
 */
async function fetchDocument(documentId) {
  console.log(`[fetchDocument] Starting fetch for document ID: ${documentId}`);
  const accessToken = getAccessToken();
  console.log(`[fetchDocument] Access token obtained: ${accessToken ? "YES" : "NO"}`);

  try {
    console.log(`[fetchDocument] Making API request to: ${CLIO_API_BASE}/documents/${documentId}.json`);
    const response = await axios.get(`${CLIO_API_BASE}/documents/${documentId}.json`, {
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json"
      },
      params: {
        fields: "id,name,matter{id,display_number,description},latest_document_version,created_at,updated_at"
      }
    });

    console.log(`[fetchDocument] Response received - Status: ${response.status}`);
    console.log(`[fetchDocument] Document data:`, JSON.stringify(response.data.data));
    return response.data.data;
  } catch (error) {
    console.error(`[fetchDocument] ERROR - Failed to fetch document ${documentId}`);
    console.error(`[fetchDocument] Error status: ${error.response?.status}`);
    console.error(`[fetchDocument] Error data:`, error.response?.data);
    console.error(`[fetchDocument] Error message:`, error.message);
    throw error;
  }
}

/**
 * Update document name in Clio
 * @param {number} documentId - The document ID
 * @param {string} newName - The new name for the document
 * @returns {Promise<object>} - Updated document data
 */
async function updateDocumentName(documentId, newName) {
  const accessToken = getAccessToken();

  try {
    const response = await axios.patch(
      `${CLIO_API_BASE}/documents/${documentId}.json`,
      {
        data: {
          name: newName
        }
      },
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json"
        }
      }
    );

    return response.data.data;
  } catch (error) {
    console.error(`Failed to update document ${documentId}:`, error.response?.data || error.message);
    throw error;
  }
}

/**
 * Create a webhook in Clio
 * @param {Object} config - Webhook configuration
 * @param {string} accessToken - Optional access token override
 * @returns {Promise<object>} - Created webhook data
 */
async function createWebhook(config, accessToken) {
  const token = accessToken || getAccessToken();
  const response = await axios.post(
    `${CLIO_API_BASE}/webhooks`,
    { data: config },
    {
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json"
      }
    }
  );
  return response.data.data;
}

/**
 * Get a single webhook by ID
 * @param {string} webhookId - Webhook ID
 * @param {string} accessToken - Optional access token override
 * @returns {Promise<object>} - Webhook data
 */
async function getWebhook(webhookId, accessToken) {
  const token = accessToken || getAccessToken();
  const fields = "id,url,status,model,fields,expires_at,shared_secret,events";

  const response = await axios.get(`${CLIO_API_BASE}/webhooks/${webhookId}.json`, {
    headers: { Authorization: `Bearer ${token}` },
    params: { fields }
  });
  return response.data.data;
}

/**
 * List all webhooks in Clio (basic list)
 * @param {string} accessToken - Optional access token override
 * @returns {Promise<Array>} - List of webhooks with basic info
 */
async function listWebhooks(accessToken) {
  const token = accessToken || getAccessToken();

  // Don't specify fields on the list endpoint - just get basic info
  const response = await axios.get(`${CLIO_API_BASE}/webhooks.json`, {
    headers: { Authorization: `Bearer ${token}` }
  });
  return response.data.data;
}

/**
 * List all webhooks with full details (fetches each webhook individually)
 * @param {string} accessToken - Optional access token override
 * @returns {Promise<Array>} - List of webhooks with full details
 */
async function listWebhooksDetailed(accessToken) {
  const token = accessToken || getAccessToken();

  // First, get the list of webhook IDs
  const webhooksList = await listWebhooks(token);

  // Then fetch each webhook individually to get full details including shared_secret
  const detailedWebhooks = await Promise.all(webhooksList.map((webhook) => getWebhook(webhook.id, token)));

  return detailedWebhooks;
}

/**
 * Update a webhook in Clio
 * @param {string} webhookId - Webhook ID
 * @param {Object} updates - Updates to apply
 * @param {string} accessToken - Optional access token override
 * @returns {Promise<object>} - Updated webhook data
 */
async function updateWebhook(webhookId, updates, accessToken) {
  const token = accessToken || getAccessToken();
  const response = await axios.put(
    `${CLIO_API_BASE}/webhooks/${webhookId}`,
    { data: updates },
    {
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json"
      }
    }
  );
  return response.data.data;
}

/**
 * Delete a webhook in Clio
 * @param {string} webhookId - Webhook ID
 * @param {string} accessToken - Optional access token override
 */
async function deleteWebhook(webhookId, accessToken) {
  const token = accessToken || getAccessToken();
  await axios.delete(`${CLIO_API_BASE}/webhooks/${webhookId}`, {
    headers: { Authorization: `Bearer ${token}` }
  });
}

/**
 * Extend webhook expiry
 * @param {string} webhookId - Webhook ID
 * @param {number} days - Number of days to extend (default 30)
 * @param {string} accessToken - Optional access token override
 * @returns {Promise<object>} - Updated webhook data
 */
async function extendWebhookExpiry(webhookId, days = 30, accessToken) {
  const newExpiry = new Date(Date.now() + days * 24 * 60 * 60 * 1000).toISOString();
  return updateWebhook(webhookId, { expires_at: newExpiry }, accessToken);
}

/**
 * Activate a webhook in Clio
 * Automatically fetches the webhook to get the shared_secret
 * @param {string} webhookId - Webhook ID
 * @param {string} accessToken - Optional access token override
 * @returns {Promise<object>} - Activated webhook data
 */
async function activateWebhook(webhookId, accessToken) {
  const token = accessToken || getAccessToken();

  // First, fetch the webhook to get the shared_secret
  const webhook = await getWebhook(webhookId, token);

  if (!webhook.shared_secret) {
    throw new Error("Webhook does not have a shared_secret. Cannot activate.");
  }

  // Then activate the webhook using the shared_secret
  const response = await axios.put(
    `${CLIO_API_BASE}/webhooks/${webhookId}/activate`,
    {},
    {
      headers: {
        Authorization: `Bearer ${token}`,
        "X-Hook-Secret": webhook.shared_secret,
        "Content-Type": "application/json"
      }
    }
  );

  return response.data.data;
}

/**
 * Download document content from Clio
 * @param {number} documentId - The document ID
 * @returns {Promise<{buffer: Buffer, filename: string, contentType: string}>} - Document data
 */
async function downloadDocument(documentId) {
  console.log(`[downloadDocument] Starting download for document ID: ${documentId}`);

  // Wait 2 seconds before proceeding
  console.log(`[downloadDocument] Waiting 4 seconds before proceeding...`);
  await new Promise((resolve) => setTimeout(resolve, 4000));
  console.log(`[downloadDocument] Wait complete, proceeding with download`);

  const accessToken = getAccessToken();
  console.log(`[downloadDocument] Access token obtained: ${accessToken ? "YES" : "NO"}`);

  try {
    console.log(`[downloadDocument] Making API request to: ${CLIO_API_BASE}/documents/${documentId}/download.json`);
    const response = await axios.get(`${CLIO_API_BASE}/documents/${documentId}/download.json`, {
      headers: {
        Authorization: `Bearer ${accessToken}`
      },
      responseType: "arraybuffer"
    });

    console.log(`[downloadDocument] API response received - Status: ${response.status}`);
    console.log(`[downloadDocument] Response headers:`, JSON.stringify(response.headers));
    console.log(`[downloadDocument] Response data size: ${response.data?.length || 0} bytes`);

    // Extract filename from Content-Disposition header if available
    const contentDisposition = response.headers["content-disposition"];
    let filename = `document_${documentId}`;
    console.log(`[downloadDocument] Content-Disposition header: ${contentDisposition || "NOT FOUND"}`);

    if (contentDisposition) {
      const match = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/);
      if (match && match[1]) {
        filename = match[1].replace(/['"]/g, "");
        console.log(`[downloadDocument] Extracted filename from header: ${filename}`);
      }
    } else {
      console.log(`[downloadDocument] Using default filename: ${filename}`);
    }

    const contentType = response.headers["content-type"] || "application/octet-stream";
    console.log(`[downloadDocument] Content-Type: ${contentType}`);

    const buffer = Buffer.from(response.data);
    console.log(`[downloadDocument] Buffer created - Size: ${buffer.length} bytes`);

    console.log(`[downloadDocument] Download successful for document ${documentId}`);
    return {
      buffer,
      filename,
      contentType
    };
  } catch (error) {
    console.error(`[downloadDocument] ERROR - Failed to download document ${documentId}`);
    console.error(`[downloadDocument] Error status: ${error.response?.status}`);
    console.error(`[downloadDocument] Error data:`, error.response?.data);
    console.error(`[downloadDocument] Error message:`, error.message);
    console.error(`[downloadDocument] Full error:`, error);
    throw error;
  }
}

/**
 * Send document to the processing API for tag extraction
 * @param {Buffer} fileBuffer - The document content as a buffer
 * @param {string} filename - The document filename
 * @param {string} contentType - The MIME type of the document
 * @param {number|string} matterId - The matter ID associated with the document
 * @param {number|string} documentId - The document ID
 * @returns {Promise<object>} - Processing result from the API
 */
async function processDocument(fileBuffer, filename, contentType, matterId, documentId) {
  console.log(`[processDocument] Starting document processing`);
  console.log(`[processDocument] Filename: ${filename}`);
  console.log(`[processDocument] Content-Type: ${contentType}`);
  console.log(`[processDocument] Matter ID: ${matterId}`);
  console.log(`[processDocument] Document ID: ${documentId}`);
  console.log(`[processDocument] Buffer size: ${fileBuffer?.length || 0} bytes`);
  console.log(`[processDocument] Target URL: ${DOCUMENT_PROCESSOR_URL}`);

  try {
    console.log(`[processDocument] Creating FormData...`);
    const form = new FormData();

    console.log(`[processDocument] Appending file to form...`);
    form.append("file", fileBuffer, {
      filename: filename,
      contentType: contentType
    });

    console.log(`[processDocument] Appending matter_id: ${matterId}`);
    form.append("matter_id", String(matterId));

    console.log(`[processDocument] Appending document_id: ${documentId}`);
    form.append("document_id", String(documentId));

    console.log(`[processDocument] FormData prepared, making POST request...`);
    const response = await axios.post(DOCUMENT_PROCESSOR_URL, form, {
      headers: {
        ...form.getHeaders(),
        accept: "application/json"
      },
      timeout: 300000 // 5 minutes - document processing can take time
    });

    console.log(`[processDocument] Response received - Status: ${response.status}`);
    console.log(`[processDocument] Response data:`, JSON.stringify(response.data));
    console.log(`[processDocument] Document processed successfully: ${filename}`);
    console.log(`[processDocument] Tags extracted: ${response.data.tags_extracted}`);

    return response.data;
  } catch (error) {
    console.error(`[processDocument] ERROR - Failed to process document ${filename}`);
    console.error(`[processDocument] Error status: ${error.response?.status}`);
    console.error(`[processDocument] Error data:`, error.response?.data);
    console.error(`[processDocument] Error message:`, error.message);
    console.error(`[processDocument] Error code:`, error.code);
    console.error(`[processDocument] Full error:`, error);
    throw error;
  }
}

module.exports = {
  getAccessToken,
  fetchMatter,
  fetchRelatedContacts,
  fetchContact,
  extractContactKeywords,
  buildWiseTimeTags,
  buildRelatedContactTags,
  sendTagsToWiseTime,
  fetchDocument,
  updateDocumentName,
  downloadDocument,
  processDocument,
  createWebhook,
  getWebhook,
  listWebhooks,
  listWebhooksDetailed,
  updateWebhook,
  deleteWebhook,
  extendWebhookExpiry,
  activateWebhook,
  CLIO_API_BASE
};
