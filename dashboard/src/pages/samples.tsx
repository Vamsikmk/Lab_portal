import React, { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Layout from '../components/Layout'
import { apiClient } from '../lib/api'
import {
  MagnifyingGlassIcon,
  FunnelIcon,
  DocumentArrowDownIcon,
  EyeIcon,
  XMarkIcon,
  BeakerIcon,
  PencilIcon,
} from '@heroicons/react/24/outline'

interface Sample {
  id: string
  customerName: string
  vendorName: string
  sampleType: string
  status: 'submitted' | 'received' | 'in_processing' | 'completed' | 'failed'
  priority: 'high' | 'medium' | 'low'
  submittedAt: string
  completedAt?: string
  fastqFileUrl?: string
  reportUrl?: string
  notes?: string
}

const StatusBadge = ({ status }: { status: string }) => {
  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'submitted':
        return 'bg-blue-100 text-blue-800'
      case 'received':
        return 'bg-purple-100 text-purple-800'
      case 'in_processing':
        return 'bg-yellow-100 text-yellow-800'
      case 'completed':
        return 'bg-green-100 text-green-800'
      case 'failed':
        return 'bg-red-100 text-red-800'
      default:
        return 'bg-secondary-100 text-secondary-800'
    }
  }

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(status)}`}>
      {status}
    </span>
  )
}

const PriorityBadge = ({ priority }: { priority: 'high' | 'medium' | 'low' }) => {
  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'bg-red-100 text-red-800'
      case 'medium':
        return 'bg-yellow-100 text-yellow-800'
      case 'low':
        return 'bg-green-100 text-green-800'
      default:
        return 'bg-secondary-100 text-secondary-800'
    }
  }

  return (
    <span className={`inline-flex items-center px-2 py-1 rounded text-xs font-medium ${getPriorityColor(priority)}`}>
      {priority.toUpperCase()}
    </span>
  )
}

interface NewSampleFormProps {
  onSubmit: (sampleData: any) => void
  onCancel: () => void
}

const NewSampleForm: React.FC<NewSampleFormProps> = ({ onSubmit, onCancel }) => {
  const [formData, setFormData] = useState({
    customer_id: '',
    sample_type: 'stool',
    notes: ''
  })
  const [selectedCustomer, setSelectedCustomer] = useState<any>(null)
  const [customerSearch, setCustomerSearch] = useState('')
  const [customerOptions, setCustomerOptions] = useState<any[]>([])
  const [showDropdown, setShowDropdown] = useState(false)
  const [searchingCustomers, setSearchingCustomers] = useState(false)

  const searchCustomers = async (query: string) => {
    if (!query || query.length < 2) {
      setCustomerOptions([])
      setShowDropdown(false)
      return
    }

    setSearchingCustomers(true)
    
    try {
      const response = await apiClient.searchCustomers(query)
      if (response.success && response.data.customers) {
        setCustomerOptions(response.data.customers)
        setShowDropdown(true)
      }
    } catch (error) {
      console.error('Error searching customers:', error)
      setCustomerOptions([])
    } finally {
      setSearchingCustomers(false)
    }
  }

  const handleCustomerSearchChange = (value: string) => {
    setCustomerSearch(value)
    
    // Clear selection if user modifies search
    if (selectedCustomer && value !== selectedCustomer.display_text) {
      setSelectedCustomer(null)
      setFormData({ ...formData, customer_id: '' })
    }
    
    // Debounce search
    const timeoutId = setTimeout(() => {
      searchCustomers(value)
    }, 300)
    
    return () => clearTimeout(timeoutId)
  }

  const selectCustomer = (customer: any) => {
    setSelectedCustomer(customer)
    setCustomerSearch(customer.display_text)
    setFormData({ ...formData, customer_id: customer.customer_id.toString() })
    setShowDropdown(false)
    setCustomerOptions([])
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedCustomer) {
      alert('Please select a customer')
      return
    }
    onSubmit(formData)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="relative">
        <label className="block text-sm font-medium text-secondary-700 mb-1">
          Customer ID
        </label>
        <input
          type="text"
          value={customerSearch}
          onChange={(e) => handleCustomerSearchChange(e.target.value)}
          className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-1 ${
            selectedCustomer 
              ? 'border-green-300 focus:ring-green-500 focus:border-green-500'
              : 'border-secondary-300 focus:ring-primary-500 focus:border-primary-500'
          }`}
          placeholder="Enter Customer ID (e.g., 264, 603)..."
          required
        />
        
        {/* Dropdown */}
        {showDropdown && customerOptions.length > 0 && (
          <div className="absolute z-10 w-full mt-1 bg-white border border-secondary-300 rounded-md shadow-lg max-h-60 overflow-auto">
            {customerOptions.map((customer) => (
              <button
                key={customer.customer_id}
                type="button"
                onClick={() => selectCustomer(customer)}
                className="w-full text-left px-3 py-2 hover:bg-secondary-50 focus:bg-secondary-50 border-b border-secondary-100 last:border-b-0"
              >
                <div className="font-medium text-secondary-900">
                  {customer.full_name}
                </div>
                <div className="text-sm text-secondary-600">
                  ID: {customer.customer_id} • {customer.email}
                </div>
              </button>
            ))}
          </div>
        )}
        
        {/* Loading indicator */}
        {searchingCustomers && (
          <p className="mt-1 text-sm text-secondary-500">Searching customers...</p>
        )}
        
        {/* Selected customer confirmation */}
        {selectedCustomer && (
          <p className="mt-1 text-sm text-green-600">
            ✓ Selected: {selectedCustomer.full_name} (ID: {selectedCustomer.customer_id})
          </p>
        )}
        
        {/* No results */}
        {customerSearch.length >= 2 && !searchingCustomers && customerOptions.length === 0 && !selectedCustomer && (
          <p className="mt-1 text-sm text-red-600">No customers found</p>
        )}
      </div>

      <div>
        <label className="block text-sm font-medium text-secondary-700 mb-1">
          Sample Type
        </label>
        <select
          value={formData.sample_type}
          onChange={(e) => setFormData({ ...formData, sample_type: e.target.value })}
          className="w-full px-3 py-2 border border-secondary-300 rounded-md focus:outline-none focus:ring-1 focus:ring-primary-500 focus:border-primary-500"
        >
          <option value="stool">Stool</option>
          <option value="saliva">Saliva</option>
          <option value="oral">Oral</option>
          <option value="skin">Skin</option>
          <option value="vaginal">Vaginal</option>
          <option value="other">Other</option>
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium text-secondary-700 mb-1">
          Notes (Optional)
        </label>
        <textarea
          value={formData.notes}
          onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
          className="w-full px-3 py-2 border border-secondary-300 rounded-md focus:outline-none focus:ring-1 focus:ring-primary-500 focus:border-primary-500"
          rows={3}
          placeholder="Any additional notes about the sample"
        />
      </div>

      <div className="flex justify-end space-x-3 pt-4">
        <button
          type="button"
          onClick={onCancel}
          className="px-4 py-2 text-sm font-medium text-secondary-700 bg-white border border-secondary-300 rounded-md hover:bg-secondary-50"
        >
          Cancel
        </button>
        <button
          type="submit"
          className="px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700"
        >
          Register Sample
        </button>
      </div>
    </form>
  )
}

export default function Samples() {
  const router = useRouter()
  const [samples, setSamples] = useState<Sample[]>([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [statusFilter, setStatusFilter] = useState<string>('all')
  const [priorityFilter, setPriorityFilter] = useState<string>('all')
  const [currentPage, setCurrentPage] = useState(1)
  const [showNewSampleModal, setShowNewSampleModal] = useState(false)
  const itemsPerPage = 10

  const fetchSamples = async () => {
    try {
      setLoading(true)
      // Call real API to get samples from database
      const response = await apiClient.getSamples()
      console.log('🔍 Samples API Response:', response)
      
      if (response.success && response.data) {
        // Handle different response formats
        const samplesData = Array.isArray(response.data) ? response.data : 
                          (response.data as any).samples ? (response.data as any).samples : []
        
        // Transform API data to match frontend interface
        const transformedSamples = samplesData.map((sample: any) => ({
          id: sample.sampleId || sample.sample_id,
          customerName: sample.customerName || sample.customer_name || 
                       (sample.metadata?.customer_name) || 'Unknown Customer',
          vendorName: sample.vendorName || 'Lab Portal',
          sampleType: sample.sampleType || sample.sample_type || 'Unknown Type', 
          status: sample.processingStatus || sample.status || 'received',
          priority: sample.priority || 'medium',
          submittedAt: sample.submittedAt || sample.received_date || sample.created_at,
          completedAt: sample.completedAt || sample.processing_completed_at,
          notes: sample.notes
        }))
        setSamples(transformedSamples)
      } else {
        // Fallback to empty array if no data
        setSamples([])
      }
      setLoading(false)
    } catch (error) {
      console.error('Failed to fetch samples:', error)
      setSamples([]) // Set empty array on error
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchSamples()
  }, [])

  // Check for URL parameters to auto-open modal or set filters
  useEffect(() => {
    if (router.query.action === 'new') {
      setShowNewSampleModal(true)
      // Remove the action parameter from URL to clean it up
      router.replace('/samples', undefined, { shallow: true })
    }
    
    if (router.query.status && typeof router.query.status === 'string') {
      setStatusFilter(router.query.status)
      // Clean up URL parameter
      router.replace('/samples', undefined, { shallow: true })
    }
  }, [router.query.action, router.query.status])

  // Filter samples based on search and filters
  const filteredSamples = samples.filter(sample => {
    const matchesSearch = searchTerm === '' || 
      sample.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      sample.customerName.toLowerCase().includes(searchTerm.toLowerCase()) ||
      sample.sampleType.toLowerCase().includes(searchTerm.toLowerCase())
    
    const matchesStatus = statusFilter === 'all' || sample.status === statusFilter
    const matchesPriority = priorityFilter === 'all' || sample.priority === priorityFilter
    
    return matchesSearch && matchesStatus && matchesPriority
  })

  // Pagination
  const totalPages = Math.ceil(filteredSamples.length / itemsPerPage)
  const startIndex = (currentPage - 1) * itemsPerPage
  const endIndex = startIndex + itemsPerPage
  const currentSamples = filteredSamples.slice(startIndex, endIndex)

  const handleStatusChange = async (sampleId: string, newStatus: string) => {
    // In a real app, this would make an API call
    setSamples(prevSamples =>
      prevSamples.map(sample =>
        sample.id === sampleId
          ? { ...sample, status: newStatus as any }
          : sample
      )
    )
  }

  if (loading) {
    return (
      <Layout title="Sample Management">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        </div>
      </Layout>
    )
  }

  return (
    <Layout title="Sample Management">
      <div className="space-y-6">
        {/* Header Actions */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
          <div className="mb-4 sm:mb-0">
            <h2 className="text-2xl font-bold text-secondary-900">Sample Management</h2>
            <p className="mt-1 text-sm text-secondary-500">
              Track and manage all sample submissions and processing
            </p>
          </div>
          <div className="flex space-x-3">
            <button className="inline-flex items-center px-4 py-2 border border-secondary-300 rounded-md shadow-sm bg-white text-sm font-medium text-secondary-700 hover:bg-secondary-50">
              <DocumentArrowDownIcon className="h-4 w-4 mr-2" />
              Export
            </button>
            <button 
              onClick={() => setShowNewSampleModal(true)}
              className="inline-flex items-center px-4 py-2 border border-transparent rounded-md shadow-sm bg-primary-600 text-sm font-medium text-white hover:bg-primary-700"
            >
              <BeakerIcon className="h-4 w-4 mr-2" />
              New Sample
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-white p-4 rounded-lg shadow-sm border border-secondary-200">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-4">
            {/* Search */}
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <MagnifyingGlassIcon className="h-5 w-5 text-secondary-400" />
              </div>
              <input
                type="text"
                placeholder="Search samples..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="block w-full pl-10 pr-3 py-2 border border-secondary-300 rounded-md leading-5 bg-white placeholder-secondary-500 focus:outline-none focus:placeholder-secondary-400 focus:ring-1 focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
              />
            </div>

            {/* Status Filter */}
            <div>
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="block w-full px-3 py-2 border border-secondary-300 bg-white rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
              >
                <option value="all">All Statuses</option>
                <option value="submitted">Submitted</option>
                <option value="received">Received</option>
                <option value="in_processing">Processing</option>
                <option value="completed">Completed</option>
                <option value="failed">Failed</option>
              </select>
            </div>

            {/* Priority Filter */}
            <div>
              <select
                value={priorityFilter}
                onChange={(e) => setPriorityFilter(e.target.value)}
                className="block w-full px-3 py-2 border border-secondary-300 bg-white rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500 sm:text-sm"
              >
                <option value="all">All Priorities</option>
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select>
            </div>

            {/* Clear Filters */}
            <div>
              <button
                onClick={() => {
                  setSearchTerm('')
                  setStatusFilter('all')
                  setPriorityFilter('all')
                }}
                className="w-full px-3 py-2 text-sm text-secondary-600 border border-secondary-300 rounded-md hover:bg-secondary-50"
              >
                Clear Filters
              </button>
            </div>
          </div>
        </div>

        {/* Sample Table */}
        <div className="bg-white shadow-sm rounded-lg border border-secondary-200 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-secondary-200">
              <thead className="bg-secondary-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Sample ID
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Customer
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Vendor
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Type
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Priority
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Submitted
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-secondary-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-secondary-200">
                {currentSamples.map((sample) => (
                  <tr key={sample.id} className="hover:bg-secondary-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-primary-600">{sample.id}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-secondary-900">{sample.customerName}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-secondary-900">{sample.vendorName}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-secondary-900">{sample.sampleType}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <StatusBadge status={sample.status} />
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <PriorityBadge priority={sample.priority} />
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-secondary-500">
                      {new Date(sample.submittedAt).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <div className="flex space-x-2">
                        <button
                          className="text-primary-600 hover:text-primary-900"
                          title="View Details"
                        >
                          <EyeIcon className="h-4 w-4" />
                        </button>
                        <button
                          className="text-secondary-600 hover:text-secondary-900"
                          title="Edit Sample"
                        >
                          <PencilIcon className="h-4 w-4" />
                        </button>
                        {sample.status === 'received' && (
                          <button
                            onClick={async () => {
                              try {
                                console.log(`Starting processing for sample ${sample.id}`)
                                const response = await apiClient.updateSampleStatus(
                                  sample.id, 
                                  'in_processing',
                                  'Processing started from lab dashboard'
                                )
                                
                                if (response.success) {
                                  console.log('Status updated successfully:', response)
                                  // Refresh the list to show updated status
                                  await fetchSamples()
                                } else {
                                  throw new Error(response.message || 'Failed to update status')
                                }
                              } catch (error) {
                                console.error('Error starting processing:', error)
                                alert('Failed to start processing. Please try again.')
                              }
                            }}
                            className="text-yellow-600 hover:text-yellow-900"
                            title="Start Processing"
                          >
                            <span className="text-xs">▶️</span>
                          </button>
                        )}
                        {sample.reportUrl && (
                          <button
                            className="text-green-600 hover:text-green-900"
                            title="Download Report"
                          >
                            <DocumentArrowDownIcon className="h-4 w-4" />
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="px-6 py-3 border-t border-secondary-200 bg-secondary-50">
            <div className="flex items-center justify-between">
              <div className="flex items-center text-sm text-secondary-500">
                Showing {startIndex + 1} to {Math.min(endIndex, filteredSamples.length)} of {filteredSamples.length} samples
              </div>
              <div className="flex space-x-2">
                <button
                  onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
                  disabled={currentPage === 1}
                  className="px-3 py-1 text-sm border border-secondary-300 rounded-md bg-white hover:bg-secondary-50 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Previous
                </button>
                <span className="px-3 py-1 text-sm text-secondary-700">
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
                  disabled={currentPage === totalPages}
                  className="px-3 py-1 text-sm border border-secondary-300 rounded-md bg-white hover:bg-secondary-50 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Next
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* New Sample Modal */}
      {showNewSampleModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-medium text-secondary-900">Register New Sample</h3>
              <button
                onClick={() => setShowNewSampleModal(false)}
                className="text-secondary-400 hover:text-secondary-600"
              >
                <XMarkIcon className="h-6 w-6" />
              </button>
            </div>
            
            <NewSampleForm 
              onSubmit={async (sampleData) => {
                try {
                  console.log('Registering sample:', sampleData)
                  const response = await apiClient.registerLabSample(sampleData)
                  console.log('Sample registered successfully:', response)
                  setShowNewSampleModal(false)
                  // Refresh samples list to show the new sample
                  await fetchSamples()
                } catch (error) {
                  console.error('Error registering sample:', error)
                  alert('Failed to register sample. Please try again.')
                }
              }}
              onCancel={() => setShowNewSampleModal(false)}
            />
          </div>
        </div>
      )}
    </Layout>
  )
}